import uuid
from datetime import datetime, timezone
from typing import Any, List
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
import redis.asyncio as redis

from app.api import deps
from app.core.redis import get_redis, redis_pool
from app.core.email import send_email
from app.core.qr import generate_signed_qr_payload, generate_qr_code_base64
from app.models.domain import User, Booking, BookingSeat, HoldGroup, SeatHold, ShowSeat, Show, Event, Venue, Seat, SeatCategory, ShowCategoryPricing, WaitlistEntry, WaitlistOffer
from app.models.enums import HoldGroupStatus, SeatStatus, BookingStatus, WaitlistEntryStatus, HoldSource, UserRole, ShowStatus
from app.schemas.booking import BookingCreate, BookingRead, BookingSeatDetail, VerifyBookingResponse
from app.schemas.exceptions import APIException
from app.websocket.manager import manager as ws_manager

router = APIRouter()

@router.post("/bookings", response_model=BookingRead, status_code=status.HTTP_201_CREATED)
async def create_booking(
    booking_in: BookingCreate,
    db: AsyncSession = Depends(deps.get_db),
    redis_client: redis.Redis = Depends(get_redis),
    current_user: User = Depends(deps.get_current_active_user)
) -> Any:
    try:
        # Lock HoldGroup
        stmt = select(HoldGroup).where(HoldGroup.id == booking_in.hold_id).with_for_update()
        hold_group = await db.scalar(stmt)
        
        if not hold_group:
            raise APIException(status_code=404, code="NOT_FOUND", message="Hold not found")
            
        if hold_group.customer_id != current_user.id:
            raise APIException(status_code=403, code="FORBIDDEN", message="Hold not owned by user")
            
        # SQLite stores naive datetimes — compare using naive UTC
        now_naive = datetime.utcnow()
        expires = hold_group.expires_at.replace(tzinfo=None) if hold_group.expires_at.tzinfo else hold_group.expires_at
        if hold_group.status != HoldGroupStatus.active or expires <= now_naive:
            raise APIException(status_code=410, code="HOLD_EXPIRED", message="Hold has expired")

        # Lock associated ShowSeats and SeatHolds
        show_seats_stmt = select(ShowSeat).join(SeatHold, SeatHold.show_seat_id == ShowSeat.id).where(
            SeatHold.hold_group_id == hold_group.id
        ).with_for_update()
        locked_show_seats = await db.scalars(show_seats_stmt)
        locked_show_seats_list = locked_show_seats.all()
        
        seat_holds_stmt = select(SeatHold).where(SeatHold.hold_group_id == hold_group.id)
        seat_holds = await db.scalars(seat_holds_stmt)
        seat_holds_list = seat_holds.all()

        for hold in seat_holds_list:
            if hold.released:
                raise APIException(status_code=409, code="CONFLICT", message="One or more seats have been released")
                
        for show_seat in locked_show_seats_list:
            if show_seat.status != SeatStatus.held:
                 raise APIException(status_code=409, code="CONFLICT", message="Seat no longer held")

        # Calculate prices
        show_id = hold_group.show_id
        pricing = await db.scalars(select(ShowCategoryPricing).where(ShowCategoryPricing.show_id == show_id))
        price_map = {p.category_id: float(p.price) for p in pricing.all()}
        
        seat_details_stmt = select(Seat, SeatCategory).join(SeatCategory, Seat.category_id == SeatCategory.id).where(
            Seat.id.in_([s.seat_id for s in locked_show_seats_list])
        )
        seat_details = await db.execute(seat_details_stmt)
        seat_category_map = {seat.id: cat for seat, cat in seat_details.all()}
        
        total_amount = 0.0
        booking_seats_to_insert = []
        response_seats = []
        
        booking_id = uuid.uuid4()
        
        for show_seat in locked_show_seats_list:
            cat = seat_category_map[show_seat.seat_id]
            price = price_map.get(cat.id, float(cat.base_price))
            total_amount += price
            
            booking_seats_to_insert.append(BookingSeat(
                booking_id=booking_id,
                show_seat_id=show_seat.id,
                price_paid=price
            ))
            
            show_seat.status = SeatStatus.booked
            show_seat.version += 1
            
        new_booking = Booking(
            id=booking_id,
            customer_id=current_user.id,
            show_id=show_id,
            total_amount=total_amount
        )
        db.add(new_booking)
        db.add_all(booking_seats_to_insert)
        
        hold_group.status = HoldGroupStatus.converted
        for hold in seat_holds_list:
            hold.released = True
            
        await db.commit()
        await db.refresh(new_booking)
        
    except IntegrityError:
        await db.rollback()
        raise APIException(status_code=409, code="CONFLICT", message="Double booking prevented by unique constraint")
    except Exception as e:
        await db.rollback()
        raise e
        
    # Delete Redis keys
    keys = [f"seat:hold:{s.id}" for s in locked_show_seats_list]
    if keys:
        await redis_client.delete(*keys)

    # Prepare response and Email
    show = await db.scalar(select(Show).where(Show.id == show_id))
    event = await db.scalar(select(Event).where(Event.id == show.event_id))
    venue = await db.scalar(select(Venue).where(Venue.id == show.venue_id))
    
    seat_labels_for_email = []
    # Re-fetch seat details to populate response correctly mapped to show_seat_id
    stmt = select(ShowSeat, Seat, SeatCategory).join(Seat, ShowSeat.seat_id == Seat.id).join(SeatCategory, Seat.category_id == SeatCategory.id).where(ShowSeat.id.in_([s.id for s in locked_show_seats_list]))
    result = await db.execute(stmt)
    
    for show_seat, seat, cat in result.all():
        price = price_map.get(cat.id, float(cat.base_price))
        label = f"{seat.row_label}-{seat.seat_number}"
        seat_labels_for_email.append(label)
        response_seats.append(BookingSeatDetail(
            show_seat_id=show_seat.id,
            seat_label=label,
            category=cat.name,
            price_paid=price
        ))

    # Generate QR Code
    qr_payload = generate_signed_qr_payload(str(new_booking.booking_reference), str(new_booking.id))
    qr_b64 = generate_qr_code_base64(qr_payload)
    
    html_body = f"""
    <h1>Booking Confirmed: {event.title}</h1>
    <p><strong>Venue:</strong> {venue.name}, {venue.address}</p>
    <p><strong>Date:</strong> {show.date} at {show.time}</p>
    <p><strong>Seats:</strong> {', '.join(seat_labels_for_email)}</p>
    <p><strong>Total Paid:</strong> ${total_amount}</p>
    <p><strong>Booking Ref:</strong> {new_booking.booking_reference}</p>
    <p>Present the QR code below at the venue:</p>
    <img src="data:image/png;base64,{qr_b64}" alt="QR Code"/>
    """
    
    await send_email(current_user.email, f"Booking Confirmation - {event.title}", html_body)

    # Broadcast seat.sold for each seat
    for show_seat in locked_show_seats_list:
        await ws_manager.broadcast_to_show(str(show_id), {
            "type": "seat.sold",
            "seat_id": str(show_seat.id),
            "user_alias": f"user_{str(current_user.id)[:4]}",
        })

    return BookingRead(
        booking_id=new_booking.id,
        booking_reference=new_booking.booking_reference,
        show_id=show_id,
        event_title=event.title,
        venue_name=venue.name,
        date=show.date,
        time=show.time,
        status=new_booking.status,
        total_amount=new_booking.total_amount,
        seats=response_seats
    )

@router.get("/bookings", response_model=List[BookingRead])
async def list_bookings(
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_user)
) -> Any:
    stmt = select(Booking, Show, Event, Venue).join(Show, Booking.show_id == Show.id).join(Event, Show.event_id == Event.id).join(Venue, Show.venue_id == Venue.id).where(Booking.customer_id == current_user.id).order_by(Booking.created_at.desc())
    result = await db.execute(stmt)
    
    bookings = []
    for booking, show, event, venue in result.all():
        # Fetch seats
        seats_stmt = select(BookingSeat, ShowSeat, Seat, SeatCategory).join(ShowSeat, BookingSeat.show_seat_id == ShowSeat.id).join(Seat, ShowSeat.seat_id == Seat.id).join(SeatCategory, Seat.category_id == SeatCategory.id).where(BookingSeat.booking_id == booking.id)
        seats_res = await db.execute(seats_stmt)
        
        b_seats = []
        for b_seat, s_seat, seat, cat in seats_res.all():
            b_seats.append(BookingSeatDetail(
                show_seat_id=s_seat.id,
                seat_label=f"{seat.row_label}-{seat.seat_number}",
                category=cat.name,
                price_paid=float(b_seat.price_paid)
            ))
            
        bookings.append(BookingRead(
            booking_id=booking.id,
            booking_reference=booking.booking_reference,
            show_id=show.id,
            event_title=event.title,
            venue_name=venue.name,
            date=show.date,
            time=show.time,
            status=booking.status,
            total_amount=float(booking.total_amount),
            seats=b_seats
        ))
    return bookings

@router.get("/bookings/{booking_reference}/verify", response_model=VerifyBookingResponse)
async def verify_booking(
    booking_reference: uuid.UUID,
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_organiser) # Organiser or Admin
) -> Any:
    stmt = select(Booking, Show, Event, Venue).join(Show, Booking.show_id == Show.id).join(Event, Show.event_id == Event.id).join(Venue, Show.venue_id == Venue.id).where(Booking.booking_reference == booking_reference)
    result = await db.execute(stmt)
    row = result.first()
    
    if not row:
        raise APIException(status_code=404, code="NOT_FOUND", message="Booking not found")
        
    booking, show, event, venue = row
    
    if booking.status == BookingStatus.cancelled:
        raise APIException(status_code=410, code="GONE", message="Booking is cancelled")
        
    seats_stmt = select(Seat).join(ShowSeat, Seat.id == ShowSeat.seat_id).join(BookingSeat, ShowSeat.id == BookingSeat.show_seat_id).where(BookingSeat.booking_id == booking.id, BookingSeat.active == True)
    seats = await db.scalars(seats_stmt)
    
    seat_labels = [f"{s.row_label}-{s.seat_number}" for s in seats.all()]
    
    return VerifyBookingResponse(
        valid=True,
        booking_reference=booking.booking_reference,
        status=booking.status,
        event_title=event.title,
        show_date=show.date,
        show_time=show.time,
        venue_name=venue.name,
        seats=seat_labels
    )

@router.post("/bookings/{booking_id}/cancel", status_code=status.HTTP_200_OK)
async def cancel_booking(
    booking_id: uuid.UUID,
    db: AsyncSession = Depends(deps.get_db),
    redis_client: redis.Redis = Depends(get_redis),
    current_user: User = Depends(deps.get_current_active_user)
) -> Any:
    stmt = select(Booking).where(Booking.id == booking_id).with_for_update()
    booking = await db.scalar(stmt)
    
    if not booking:
        raise APIException(status_code=404, code="NOT_FOUND", message="Booking not found")
        
    if current_user.role != UserRole.admin and booking.customer_id != current_user.id:
        raise APIException(status_code=403, code="FORBIDDEN", message="Cannot cancel this booking")
        
    if booking.status != BookingStatus.confirmed:
        raise APIException(status_code=409, code="CONFLICT", message="Booking is not confirmed")
        
    # SQLite stores naive UTC — compare with naive utcnow
    show = await db.scalar(select(Show).where(Show.id == booking.show_id))
    now_naive = datetime.utcnow()
    show_dt = datetime.combine(show.date, show.time)
    if show.status != ShowStatus.scheduled or show_dt < now_naive:
        raise APIException(status_code=409, code="CONFLICT", message="Cannot cancel past or cancelled shows")
        
    booking.status = BookingStatus.cancelled
    
    b_seats_stmt = select(BookingSeat, ShowSeat, Seat).join(ShowSeat, BookingSeat.show_seat_id == ShowSeat.id).join(Seat, ShowSeat.seat_id == Seat.id).where(BookingSeat.booking_id == booking_id).with_for_update()
    b_seats_res = await db.execute(b_seats_stmt)
    
    from app.core.config import settings
    import json
    
    for b_seat, show_seat, seat in b_seats_res.all():
        b_seat.active = False
        
        # Check waitlist
        waitlist_stmt = select(WaitlistEntry).where(
            WaitlistEntry.show_id == booking.show_id,
            WaitlistEntry.category_id == seat.category_id,
            WaitlistEntry.status == WaitlistEntryStatus.waiting
        ).order_by(WaitlistEntry.joined_at.asc(), WaitlistEntry.id.asc()).limit(1).with_for_update(skip_locked=True)
        
        waitlist_entry = await db.scalar(waitlist_stmt)
        
        if waitlist_entry:
            # Create offer — use naive UTC for SQLite compatibility
            offer_ttl = settings.WAITLIST_OFFER_TTL_SECONDS
            expires_at = datetime.utcnow() + timedelta(seconds=offer_ttl)
            
            waitlist_entry.status = WaitlistEntryStatus.offered
            
            offer = WaitlistOffer(
                waitlist_entry_id=waitlist_entry.id,
                show_seat_id=show_seat.id,
                expires_at=expires_at
            )
            db.add(offer)
            
            hg = HoldGroup(
                show_id=booking.show_id,
                customer_id=waitlist_entry.customer_id,
                source=HoldSource.waitlist_offer,
                expires_at=expires_at
            )
            db.add(hg)
            
            # Using flush to get IDs
            await db.flush()
            
            sh = SeatHold(
                hold_group_id=hg.id,
                show_seat_id=show_seat.id,
                customer_id=waitlist_entry.customer_id,
                expires_at=expires_at
            )
            db.add(sh)
            
            show_seat.status = SeatStatus.held
            show_seat.version += 1
            
            # Set redis key
            key = f"seat:hold:{show_seat.id}"
            val = json.dumps({
                "hold_group_id": str(hg.id),
                "customer_id": str(waitlist_entry.customer_id),
                "show_seat_id": str(show_seat.id)
            })
            await redis_client.set(key, val, nx=True, px=offer_ttl * 1000)
            
            # TODO: Send offer email to waitlist_entry.customer_id
            
        else:
            show_seat.status = SeatStatus.available
            show_seat.version += 1
            # Clean up potential redis keys just in case
            await redis_client.delete(f"seat:hold:{show_seat.id}")
            
    await db.commit()
    # Broadcast seat status updates
    await ws_manager.broadcast_to_show(str(booking.show_id), {
        "type": "seat.release",
        "user_alias": f"user_{str(current_user.id)[:4]}",
    })
    return {"message": "Booking cancelled successfully"}
