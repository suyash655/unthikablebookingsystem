import uuid
import json
from datetime import datetime, timedelta, timezone
from typing import Any
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
import redis.asyncio as redis

from app.api import deps
from app.core.config import settings
from app.core.redis import get_redis
from app.models.domain import User, Show, ShowSeat, Seat, HoldGroup, SeatHold, SeatCategory, ShowCategoryPricing
from app.models.enums import SeatStatus, HoldSource, ShowStatus, HoldGroupStatus, UserRole
from app.schemas.hold import HoldCreate, HoldRead, HoldSeatDetail
from app.schemas.exceptions import APIException
from app.websocket.manager import manager as ws_manager

router = APIRouter()

@router.post("/shows/{show_id}/holds", response_model=HoldRead, status_code=status.HTTP_201_CREATED)
async def create_hold(
    show_id: uuid.UUID,
    hold_in: HoldCreate,
    db: AsyncSession = Depends(deps.get_db),
    redis_client: redis.Redis = Depends(get_redis),
    current_customer: User = Depends(deps.get_current_active_user)
) -> Any:
    return await create_hold_logic(show_id, hold_in, db, redis_client, current_customer)

async def create_hold_logic(
    show_id: uuid.UUID,
    hold_in: HoldCreate,
    db: AsyncSession,
    redis_client: redis.Redis,
    current_customer: User
) -> HoldRead:
    # 1. Validate Input
    if not hold_in.seat_ids:
        raise APIException(status_code=422, code="VALIDATION_ERROR", message="No seats provided")
        
    seat_ids = list(set(hold_in.seat_ids)) # Ensure unique
    if len(seat_ids) > settings.MAX_SEATS_PER_HOLD:
        raise APIException(status_code=422, code="VALIDATION_ERROR", message=f"Cannot hold more than {settings.MAX_SEATS_PER_HOLD} seats")

    show = await db.scalar(select(Show).where(Show.id == show_id))
    if not show:
        raise APIException(status_code=404, code="NOT_FOUND", message="Show not found")
        
    if show.status != ShowStatus.scheduled:
        raise APIException(status_code=422, code="VALIDATION_ERROR", message="Show is not scheduled")
        
    # Checking duplicate active holds for same show
    existing_hold = await db.scalar(
        select(HoldGroup).where(
            HoldGroup.show_id == show_id,
            HoldGroup.customer_id == current_customer.id,
            HoldGroup.status == HoldGroupStatus.active
        )
    )
    if existing_hold:
         raise APIException(status_code=409, code="CONFLICT", message="Customer already has an active hold for this show")

    ttl = settings.SEAT_HOLD_TTL_SECONDS
    expires_at = datetime.utcnow() + timedelta(seconds=ttl)
    hold_group_id = uuid.uuid4()
    
    # 2. Redis `SET NX PX` Layer
    redis_keys_set = []
    failed_seats = []
    
    for seat_id in seat_ids:
        key = f"seat:hold:{seat_id}"
        val = json.dumps({
            "hold_group_id": str(hold_group_id),
            "customer_id": str(current_customer.id),
            "show_seat_id": str(seat_id)
        })
        success = await redis_client.set(key, val, nx=True, px=ttl * 1000)
        if success:
            redis_keys_set.append(key)
        else:
            failed_seats.append(str(seat_id))
            
    if failed_seats:
        # Undo Redis sets
        if redis_keys_set:
            await redis_client.delete(*redis_keys_set)
        raise APIException(
            status_code=409, 
            code="SEAT_ALREADY_HELD", 
            message="One or more selected seats are unavailable.",
            details={"seat_ids": failed_seats}
        )
        
    # 3. Postgres Layer
    try:
        # Lock rows
        stmt = select(ShowSeat).where(ShowSeat.id.in_(seat_ids)).with_for_update()
        locked_seats = await db.scalars(stmt)
        locked_seats_list = locked_seats.all()
        
        if len(locked_seats_list) != len(seat_ids):
             raise APIException(status_code=422, code="VALIDATION_ERROR", message="One or more seats do not belong to this show")
             
        for seat in locked_seats_list:
            if seat.status != SeatStatus.available:
                raise APIException(status_code=409, code="SEAT_ALREADY_HELD", message="Seat is not available in database")
                
        # Release stale expired hold rows just in case sweep missed it
        await db.execute(
            update(SeatHold)
            .where(SeatHold.show_seat_id.in_(seat_ids), SeatHold.released == False, SeatHold.expires_at <= datetime.utcnow())
            .values(released=True)
        )
        
        # Insert HoldGroup
        new_hold_group = HoldGroup(
            id=hold_group_id,
            show_id=show_id,
            customer_id=current_customer.id,
            source=HoldSource.customer,
            expires_at=expires_at
        )
        db.add(new_hold_group)
        
        # Insert SeatHolds & Update ShowSeats
        for seat in locked_seats_list:
            db.add(SeatHold(
                hold_group_id=hold_group_id,
                show_seat_id=seat.id,
                customer_id=current_customer.id,
                expires_at=expires_at
            ))
            seat.status = SeatStatus.held
            seat.version += 1
            
        await db.commit()
    except Exception as e:
        await db.rollback()
        # Delete Redis keys
        if redis_keys_set:
            await redis_client.delete(*redis_keys_set)
        raise e
        
    # 4. Fetch details for response
    # We need category pricing and seat details
    # Just loading it here for the response
    stmt = select(ShowSeat, Seat, SeatCategory).join(Seat, ShowSeat.seat_id == Seat.id).join(SeatCategory, Seat.category_id == SeatCategory.id).where(ShowSeat.id.in_(seat_ids))
    result = await db.execute(stmt)
    
    pricing = await db.scalars(select(ShowCategoryPricing).where(ShowCategoryPricing.show_id == show_id))
    price_map = {p.category_id: float(p.price) for p in pricing.all()}
    
    response_seats = []
    total_amount = 0.0
    
    for show_seat, seat, cat in result.all():
        price = price_map.get(cat.id, float(cat.base_price))
        total_amount += price
        response_seats.append(HoldSeatDetail(
            show_seat_id=show_seat.id,
            seat_label=f"{seat.row_label}-{seat.seat_number}",
            category=cat.name,
            price=price
        ))
        
    # Broadcast seat update over WebSocket
    for seat_id in seat_ids:
        await ws_manager.broadcast_to_show(str(show_id), {
            "type": "seat.hold",
            "seat_id": str(seat_id),
            "user_alias": f"user_{str(current_customer.id)[:4]}",
            "ttl_s": ttl,
        })
        
    return HoldRead(
        hold_id=hold_group_id,
        show_id=show_id,
        expires_at=expires_at,
        ttl_seconds=ttl,
        seats=response_seats,
        total_amount=total_amount
    )

@router.delete("/holds/{hold_id}", status_code=status.HTTP_204_NO_CONTENT)
async def release_hold(
    hold_id: uuid.UUID,
    db: AsyncSession = Depends(deps.get_db),
    redis_client: redis.Redis = Depends(get_redis),
    current_user: User = Depends(deps.get_current_active_user)
):
    # 1. Verify ownership and lock
    stmt = select(HoldGroup).where(HoldGroup.id == hold_id).with_for_update()
    hold_group = await db.scalar(stmt)
    
    if not hold_group:
        return
        
    if current_user.role != UserRole.admin and hold_group.customer_id != current_user.id:
        raise APIException(status_code=403, code="FORBIDDEN", message="Cannot release hold owned by another user")
        
    if hold_group.status != HoldGroupStatus.active:
        return # Idempotent release
        
    hold_group.status = HoldGroupStatus.released
    
    holds_stmt = select(SeatHold).where(SeatHold.hold_group_id == hold_id).with_for_update()
    holds = await db.scalars(holds_stmt)
    
    seat_ids_to_update = []
    for h in holds.all():
        h.released = True
        seat_ids_to_update.append(h.show_seat_id)
        
    if seat_ids_to_update:
        show_seats_stmt = select(ShowSeat).where(ShowSeat.id.in_(seat_ids_to_update), ShowSeat.status == SeatStatus.held).with_for_update()
        show_seats = await db.scalars(show_seats_stmt)
        for s in show_seats.all():
            s.status = SeatStatus.available
            s.version += 1
            
    await db.commit()
    
    # Delete redis keys
    keys = [f"seat:hold:{sid}" for sid in seat_ids_to_update]
    if keys:
        await redis_client.delete(*keys)
        
    # Broadcast seat release
    for sid in seat_ids_to_update:
        await ws_manager.broadcast_to_show(str(hold_group.show_id), {
            "type": "seat.release",
            "seat_id": str(sid),
            "user_alias": f"user_{str(current_user.id)[:4]}",
        })
    return
