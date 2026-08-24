import uuid
from datetime import datetime, timedelta, timezone
from typing import Any
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update
from sqlalchemy.exc import IntegrityError
import redis.asyncio as redis

from app.api import deps
from app.core.config import settings
from app.core.redis import get_redis
from app.models.domain import User, WaitlistEntry, WaitlistOffer, Show, SeatCategory, ShowSeat, Booking, BookingSeat, HoldGroup, SeatHold, Seat
from app.models.enums import WaitlistEntryStatus, WaitlistOfferStatus, ShowStatus, HoldGroupStatus, HoldSource, SeatStatus
from app.schemas.waitlist import WaitlistJoinRequest, WaitlistEntryRead, WaitlistOfferRead, WaitlistDashboard, WaitlistOfferAccept
from app.schemas.exceptions import APIException
from app.core.qr import generate_signed_qr_payload, generate_qr_code_base64
from app.core.email import send_email

router = APIRouter()

@router.post("/waitlist", response_model=WaitlistEntryRead, status_code=status.HTTP_201_CREATED)
async def join_waitlist(
    req: WaitlistJoinRequest,
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_user)
) -> Any:
    show = await db.scalar(select(Show).where(Show.id == req.show_id))
    if not show or show.status != ShowStatus.scheduled:
         raise APIException(status_code=404, code="NOT_FOUND", message="Valid scheduled show not found")
         
    cat = await db.scalar(select(SeatCategory).where(SeatCategory.id == req.category_id, SeatCategory.venue_id == show.venue_id))
    if not cat:
         raise APIException(status_code=422, code="VALIDATION_ERROR", message="Category does not belong to show's venue")
         
    # Check for duplicate
    existing = await db.scalar(select(WaitlistEntry).where(
        WaitlistEntry.show_id == req.show_id,
        WaitlistEntry.category_id == req.category_id,
        WaitlistEntry.customer_id == current_user.id,
        WaitlistEntry.status.in_([WaitlistEntryStatus.waiting, WaitlistEntryStatus.offered])
    ))
    if existing:
         raise APIException(status_code=409, code="CONFLICT", message="Already active on waitlist for this show/category")
         
    new_entry = WaitlistEntry(
        show_id=req.show_id,
        category_id=req.category_id,
        customer_id=current_user.id
    )
    db.add(new_entry)
    
    try:
        await db.commit()
        await db.refresh(new_entry)
    except IntegrityError:
        await db.rollback()
        raise APIException(status_code=409, code="CONFLICT", message="Already active on waitlist")
        
    # Calculate position
    count_stmt = select(func.count()).select_from(WaitlistEntry).where(
        WaitlistEntry.show_id == req.show_id,
        WaitlistEntry.category_id == req.category_id,
        WaitlistEntry.status == WaitlistEntryStatus.waiting,
        WaitlistEntry.joined_at < new_entry.joined_at
    )
    position = await db.scalar(count_stmt) or 0
    position += 1
    
    return WaitlistEntryRead(
        id=new_entry.id,
        show_id=new_entry.show_id,
        category_id=new_entry.category_id,
        status=new_entry.status,
        position=position,
        joined_at=new_entry.joined_at
    )

@router.get("/waitlist", response_model=WaitlistDashboard)
async def get_waitlist_dashboard(
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_user)
) -> Any:
    # Get entries
    entries_stmt = select(WaitlistEntry).where(WaitlistEntry.customer_id == current_user.id, WaitlistEntry.status.in_([WaitlistEntryStatus.waiting, WaitlistEntryStatus.offered]))
    entries = await db.scalars(entries_stmt)
    
    entries_res = []
    for entry in entries.all():
        count_stmt = select(func.count()).select_from(WaitlistEntry).where(
            WaitlistEntry.show_id == entry.show_id,
            WaitlistEntry.category_id == entry.category_id,
            WaitlistEntry.status == WaitlistEntryStatus.waiting,
            WaitlistEntry.joined_at < entry.joined_at
        )
        pos = await db.scalar(count_stmt) or 0
        entries_res.append(WaitlistEntryRead(
            id=entry.id,
            show_id=entry.show_id,
            category_id=entry.category_id,
            status=entry.status,
            position=pos + 1,
            joined_at=entry.joined_at
        ))
        
    # Get offers
    offers_stmt = select(WaitlistOffer, ShowSeat, Seat).join(WaitlistEntry, WaitlistOffer.waitlist_entry_id == WaitlistEntry.id).join(ShowSeat, WaitlistOffer.show_seat_id == ShowSeat.id).join(Seat, ShowSeat.seat_id == Seat.id).where(WaitlistEntry.customer_id == current_user.id, WaitlistOffer.status == WaitlistOfferStatus.pending)
    offers = await db.execute(offers_stmt)
    
    offers_res = []
    for offer, show_seat, seat in offers.all():
        offers_res.append(WaitlistOfferRead(
            id=offer.id,
            show_seat_id=offer.show_seat_id,
            seat_label=f"{seat.row_label}-{seat.seat_number}",
            expires_at=offer.expires_at,
            status=offer.status
        ))
        
    return WaitlistDashboard(entries=entries_res, offers=offers_res)

@router.post("/waitlist/offers/{offer_id}/accept", status_code=status.HTTP_201_CREATED)
async def accept_offer(
    offer_id: uuid.UUID,
    req: WaitlistOfferAccept,
    db: AsyncSession = Depends(deps.get_db),
    redis_client: redis.Redis = Depends(get_redis),
    current_user: User = Depends(deps.get_current_active_user)
) -> Any:
    # 1. Start transaction & lock
    stmt = select(WaitlistOffer, WaitlistEntry, HoldGroup, ShowSeat).join(
        WaitlistEntry, WaitlistOffer.waitlist_entry_id == WaitlistEntry.id
    ).join(
        SeatHold, SeatHold.show_seat_id == WaitlistOffer.show_seat_id
    ).join(
        HoldGroup, SeatHold.hold_group_id == HoldGroup.id
    ).join(
        ShowSeat, WaitlistOffer.show_seat_id == ShowSeat.id
    ).where(
        WaitlistOffer.id == offer_id,
        HoldGroup.source == HoldSource.waitlist_offer,
        HoldGroup.status == HoldGroupStatus.active
    ).with_for_update()
    
    res = await db.execute(stmt)
    row = res.first()
    if not row:
         raise APIException(status_code=404, code="NOT_FOUND", message="Offer or Hold not found")
         
    offer, entry, hold_group, show_seat = row
    
    # 2. Verify
    if offer.status != WaitlistOfferStatus.pending or offer.expires_at <= datetime.utcnow():
         raise APIException(status_code=410, code="GONE", message="Offer expired")
         
    if entry.customer_id != current_user.id:
         raise APIException(status_code=403, code="FORBIDDEN", message="Offer not owned by user")
         
    if show_seat.status != SeatStatus.held:
         raise APIException(status_code=409, code="CONFLICT", message="Seat no longer held for offer")
         
    # 3. Accept Offer -> Create Booking
    # Note: In a real system you'd calculate exact price from show_pricing
    
    booking_id = uuid.uuid4()
    # Simplified price fetch
    from app.models.domain import ShowCategoryPricing
    price_stmt = select(ShowCategoryPricing).where(ShowCategoryPricing.show_id == entry.show_id, ShowCategoryPricing.category_id == entry.category_id)
    pricing = await db.scalar(price_stmt)
    price = pricing.price if pricing else 0.0 # Fallback should be seat cat base price
    
    new_booking = Booking(
        id=booking_id,
        customer_id=current_user.id,
        show_id=entry.show_id,
        total_amount=price
    )
    db.add(new_booking)
    
    b_seat = BookingSeat(
        booking_id=booking_id,
        show_seat_id=show_seat.id,
        price_paid=price
    )
    db.add(b_seat)
    
    show_seat.status = SeatStatus.booked
    show_seat.version += 1
    
    offer.status = WaitlistOfferStatus.accepted
    entry.status = WaitlistEntryStatus.converted
    hold_group.status = HoldGroupStatus.converted
    
    # Mark SeatHold released
    seat_hold = await db.scalar(select(SeatHold).where(SeatHold.hold_group_id == hold_group.id))
    if seat_hold:
        seat_hold.released = True
        
    try:
        await db.commit()
    except Exception as e:
        await db.rollback()
        raise e
        
    # Delete redis key
    await redis_client.delete(f"seat:hold:{show_seat.id}")
    
    return {"message": "Offer accepted and booking confirmed"}
