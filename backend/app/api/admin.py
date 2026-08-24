from typing import Any, List
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
import uuid

from app.api import deps
from app.models.domain import User, Venue, SeatCategory, Seat
from app.schemas.venue import VenueCreate, VenueRead, CategoryCreate, CategoryRead, SeatBulkCreate, SeatRead
from app.schemas.exceptions import APIException

router = APIRouter()

@router.post("/venues", response_model=VenueRead, status_code=status.HTTP_201_CREATED)
async def create_venue(
    venue_in: VenueCreate,
    db: AsyncSession = Depends(deps.get_db),
    current_admin: User = Depends(deps.get_current_active_admin)
) -> Any:
    new_venue = Venue(
        name=venue_in.name,
        address=venue_in.address,
        created_by_admin_id=current_admin.id
    )
    db.add(new_venue)
    await db.commit()
    await db.refresh(new_venue)
    return new_venue

@router.get("/venues", response_model=List[VenueRead])
async def list_venues(
    db: AsyncSession = Depends(deps.get_db),
    current_admin: User = Depends(deps.get_current_active_admin)
) -> Any:
    venues = await db.scalars(select(Venue))
    return venues.all()

@router.post("/venues/{venue_id}/categories", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
async def create_category(
    venue_id: uuid.UUID,
    category_in: CategoryCreate,
    db: AsyncSession = Depends(deps.get_db),
    current_admin: User = Depends(deps.get_current_active_admin)
) -> Any:
    venue = await db.scalar(select(Venue).where(Venue.id == venue_id))
    if not venue:
         raise APIException(
            status_code=status.HTTP_404_NOT_FOUND,
            code="NOT_FOUND",
            message="Venue not found",
        )
    
    new_category = SeatCategory(
        venue_id=venue_id,
        name=category_in.name,
        base_price=category_in.base_price,
        color_hex=category_in.color_hex
    )
    db.add(new_category)
    try:
        await db.commit()
        await db.refresh(new_category)
    except IntegrityError:
        await db.rollback()
        raise APIException(
            status_code=status.HTTP_409_CONFLICT,
            code="CONFLICT",
            message="Category with this name already exists for this venue"
        )
    return new_category

@router.post("/venues/{venue_id}/seats/bulk", status_code=status.HTTP_201_CREATED)
async def create_seats_bulk(
    venue_id: uuid.UUID,
    seats_in: SeatBulkCreate,
    db: AsyncSession = Depends(deps.get_db),
    current_admin: User = Depends(deps.get_current_active_admin)
) -> Any:
    # Verify venue
    venue = await db.scalar(select(Venue).where(Venue.id == venue_id))
    if not venue:
         raise APIException(status_code=404, code="NOT_FOUND", message="Venue not found")
         
    created_count = 0
    new_seats = []
    for row in seats_in.rows:
        # Verify category exists for venue
        cat = await db.scalar(select(SeatCategory).where(SeatCategory.id == row.category_id, SeatCategory.venue_id == venue_id))
        if not cat:
             raise APIException(
                 status_code=422,
                 code="VALIDATION_ERROR",
                 message=f"Category {row.category_id} not found in venue"
             )
        
        for i in range(row.seat_count):
            new_seat = Seat(
                venue_id=venue_id,
                category_id=row.category_id,
                row_label=row.row_label,
                seat_number=i + 1,
                x_coord=row.start_x + (i * row.x_step),
                y_coord=row.start_y + (i * row.y_step)
            )
            new_seats.append(new_seat)
            
    db.add_all(new_seats)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise APIException(
            status_code=409,
            code="CONFLICT",
            message="One or more seats already exist or conflict with coordinates"
        )
        
    return {"created_count": len(new_seats)}
