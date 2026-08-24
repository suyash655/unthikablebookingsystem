from typing import Any, List, Optional
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
import uuid
import redis.asyncio as redis

from app.api import deps
from app.core.redis import get_redis
from app.models.domain import User, Event, Show, Venue, SeatCategory, ShowCategoryPricing, Seat, ShowSeat, SeatStatus
from app.schemas.event import EventCreate, EventRead, ShowCreate, ShowRead, ShowSeatmapRead, ShowSeatRead, SeatMapCategory
from app.schemas.hold import HoldCreate, HoldRead
from app.schemas.exceptions import APIException
from app.models.enums import UserRole

router = APIRouter()

@router.post("/events", response_model=EventRead, status_code=status.HTTP_201_CREATED)
async def create_event(
    event_in: EventCreate,
    db: AsyncSession = Depends(deps.get_db),
    current_organiser: User = Depends(deps.get_current_active_organiser)
) -> Any:
    new_event = Event(
        title=event_in.title,
        description=event_in.description,
        type=event_in.type,
        poster_url=event_in.poster_url,
        organiser_id=current_organiser.id
    )
    db.add(new_event)
    await db.commit()
    await db.refresh(new_event)
    return new_event

@router.get("/events", response_model=List[EventRead])
async def list_events(
    db: AsyncSession = Depends(deps.get_db),
    type: Optional[str] = None
) -> Any:
    stmt = select(Event)
    if type:
        stmt = stmt.where(Event.type == type)
    events = await db.scalars(stmt)
    return events.all()

@router.get("/events/{event_id}", response_model=EventRead)
async def get_event(
    event_id: uuid.UUID,
    db: AsyncSession = Depends(deps.get_db)
) -> Any:
    event = await db.scalar(select(Event).where(Event.id == event_id))
    if not event:
        raise APIException(status_code=404, code="NOT_FOUND", message="Event not found")
    return event

@router.post("/shows", response_model=ShowRead, status_code=status.HTTP_201_CREATED)
async def create_show(
    show_in: ShowCreate,
    db: AsyncSession = Depends(deps.get_db),
    current_organiser: User = Depends(deps.get_current_active_organiser)
) -> Any:
    # Verify event ownership or admin
    event = await db.scalar(select(Event).where(Event.id == show_in.event_id))
    if not event:
        raise APIException(status_code=404, code="NOT_FOUND", message="Event not found")
    
    if current_organiser.role != UserRole.admin and event.organiser_id != current_organiser.id:
        raise APIException(status_code=403, code="FORBIDDEN", message="Cannot add shows to this event")
        
    new_show = Show(
        event_id=show_in.event_id,
        venue_id=show_in.venue_id,
        date=show_in.date,
        time=show_in.time
    )
    db.add(new_show)
    await db.commit()
    await db.refresh(new_show)
    
    # Apply category pricing
    pricing_entries = []
    for p in show_in.pricing:
        pricing_entries.append(ShowCategoryPricing(
            show_id=new_show.id,
            category_id=p.category_id,
            price=p.price
        ))
    if pricing_entries:
        db.add_all(pricing_entries)
        
    # Generate ShowSeats for all seats in the venue
    seats = await db.scalars(select(Seat).where(Seat.venue_id == show_in.venue_id))
    show_seats = []
    for seat in seats.all():
        show_seats.append(ShowSeat(
            show_id=new_show.id,
            seat_id=seat.id,
            status=SeatStatus.available
        ))
    
    if show_seats:
        db.add_all(show_seats)
        
    await db.commit()
    return new_show

@router.get("/shows/{show_id}", response_model=ShowRead)
async def get_show(
    show_id: uuid.UUID,
    db: AsyncSession = Depends(deps.get_db)
) -> Any:
    show = await db.scalar(select(Show).where(Show.id == show_id))
    if not show:
        raise APIException(status_code=404, code="NOT_FOUND", message="Show not found")
    return show

@router.get("/events/{event_id}/shows", response_model=List[ShowRead])
async def get_event_shows(
    event_id: uuid.UUID,
    db: AsyncSession = Depends(deps.get_db)
) -> Any:
    shows = await db.scalars(select(Show).where(Show.event_id == event_id))
    return shows.all()

@router.get("/events/{event_id}/seatmap", response_model=ShowSeatmapRead)
async def get_event_seatmap(
    event_id: uuid.UUID,
    db: AsyncSession = Depends(deps.get_db),
    token: str = Depends(deps.reusable_oauth2)
) -> Any:
    # For demo, get the first show for this event
    show = await db.scalar(select(Show).where(Show.event_id == event_id))
    if not show:
        raise APIException(status_code=404, code="NOT_FOUND", message="No shows found for this event")
    
    # Reuse the existing seatmap logic
    return await get_seatmap_impl(show.id, db, token)

async def get_seatmap_impl(show_id: uuid.UUID, db: AsyncSession, token: str) -> ShowSeatmapRead:
    from app.models.domain import HoldGroup, SeatHold
    from app.core.security import ALGORITHM
    from app.schemas.auth import TokenPayload
    from jose import jwt
    from app.core.config import settings
    
    show = await db.scalar(select(Show).where(Show.id == show_id))
    if not show:
        raise APIException(status_code=404, code="NOT_FOUND", message="Show not found")
        
    event = await db.scalar(select(Event).where(Event.id == show.event_id))
    venue = await db.scalar(select(Venue).where(Venue.id == show.venue_id))
    
    categories = await db.scalars(select(SeatCategory).where(SeatCategory.venue_id == venue.id))
    cat_list = list(categories.all())
    
    pricing = await db.scalars(select(ShowCategoryPricing).where(ShowCategoryPricing.show_id == show_id))
    price_map = {p.category_id: float(p.price) for p in pricing.all()}
    
    cat_response = [
        SeatMapCategory(
            id=c.id,
            name=c.name,
            color_hex=c.color_hex,
            price=price_map.get(c.id, float(c.base_price))
        )
        for c in cat_list
    ]
    
    # Get seats and show_seats
    stmt = select(ShowSeat, Seat).join(Seat, ShowSeat.seat_id == Seat.id).where(ShowSeat.show_id == show_id)
    result = await db.execute(stmt)
    
    seats_response = []
    for show_seat, seat in result.all():
        seats_response.append(ShowSeatRead(
            show_seat_id=show_seat.id,
            seat_id=seat.id,
            row_label=seat.row_label,
            seat_number=seat.seat_number,
            x_coord=seat.x_coord,
            y_coord=seat.y_coord,
            category_id=seat.category_id,
            status=show_seat.status.value,
            version=show_seat.version
        ))
        
    my_active_hold = None
    if token:
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])
            user_id = uuid.UUID(payload.get("sub"))
            # Find active hold
            from app.models.enums import HoldGroupStatus
            hold_group = await db.scalar(
                select(HoldGroup)
                .where(
                    HoldGroup.show_id == show_id,
                    HoldGroup.customer_id == user_id,
                    HoldGroup.status == HoldGroupStatus.active
                )
            )
            if hold_group:
                holds = await db.scalars(select(SeatHold).where(SeatHold.hold_group_id == hold_group.id, SeatHold.released == False))
                seat_ids = [h.show_seat_id for h in holds.all()]
                if seat_ids:
                    from app.schemas.event import ActiveHoldRead
                    my_active_hold = ActiveHoldRead(
                        hold_id=hold_group.id,
                        expires_at=hold_group.expires_at,
                        show_seat_ids=seat_ids
                    )
        except Exception:
            pass # Invalid token, ignore
            
    return ShowSeatmapRead(
        show_id=show.id,
        event={"id": str(event.id), "title": event.title, "type": event.type.value},
        venue={"id": str(venue.id), "name": venue.name, "address": venue.address},
        date=show.date,
        time=show.time,
        categories=cat_response,
        seats=seats_response,
        my_active_hold=my_active_hold
    )

@router.get("/shows/{show_id}/seatmap", response_model=ShowSeatmapRead)
async def get_seatmap(
    show_id: uuid.UUID,
    db: AsyncSession = Depends(deps.get_db),
    token: str = Depends(deps.reusable_oauth2)
) -> Any:
    return await get_seatmap_impl(show_id, db, token)

@router.post("/events/{event_id}/holds", response_model=HoldRead, status_code=status.HTTP_201_CREATED)
async def create_hold_for_event(
    event_id: uuid.UUID,
    hold_in: HoldCreate,
    db: AsyncSession = Depends(deps.get_db),
    redis_client: redis.Redis = Depends(get_redis),
    current_customer: User = Depends(deps.get_current_active_user)
) -> Any:
    # Get the first show for this event
    show = await db.scalar(select(Show).where(Show.event_id == event_id))
    if not show:
        raise APIException(status_code=404, code="NOT_FOUND", message="No shows found for this event")
    
    # Import and use the holds logic
    from app.api.holds import create_hold_logic
    return await create_hold_logic(show.id, hold_in, db, redis_client, current_customer)
