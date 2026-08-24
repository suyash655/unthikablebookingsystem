from pydantic import BaseModel, ConfigDict
from typing import List, Optional
from uuid import UUID
from datetime import datetime

class VenueBase(BaseModel):
    name: str
    address: str

class VenueCreate(VenueBase):
    pass

class VenueRead(VenueBase):
    id: UUID
    created_by_admin_id: UUID
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class CategoryBase(BaseModel):
    name: str
    base_price: float
    color_hex: str

class CategoryCreate(CategoryBase):
    pass

class CategoryRead(CategoryBase):
    id: UUID
    venue_id: UUID
    
    model_config = ConfigDict(from_attributes=True)

class SeatBulkRow(BaseModel):
    row_label: str
    seat_count: int
    category_id: UUID
    start_x: int
    start_y: int
    x_step: int
    y_step: int

class SeatBulkCreate(BaseModel):
    rows: List[SeatBulkRow]

class SeatRead(BaseModel):
    id: UUID
    venue_id: UUID
    category_id: UUID
    row_label: str
    seat_number: int
    x_coord: int
    y_coord: int
    
    model_config = ConfigDict(from_attributes=True)

class VenueDetail(VenueRead):
    categories: List[CategoryRead] = []
    # Optionally include seats, but usually too large for full venue detail payload
