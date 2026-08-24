from pydantic import BaseModel, ConfigDict
from typing import List, Optional
from uuid import UUID
from datetime import datetime, date, time
from app.models.enums import EventType, ShowStatus, SeatStatus

class EventBase(BaseModel):
    title: str
    description: Optional[str] = None
    type: EventType
    poster_url: Optional[str] = None

class EventCreate(EventBase):
    pass

class EventRead(EventBase):
    id: UUID
    organiser_id: UUID
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class ShowPricingCreate(BaseModel):
    category_id: UUID
    price: float

class ShowCreate(BaseModel):
    event_id: UUID
    venue_id: UUID
    date: date
    time: time
    pricing: List[ShowPricingCreate] = []

class ShowRead(BaseModel):
    id: UUID
    event_id: UUID
    venue_id: UUID
    date: date
    time: time
    status: ShowStatus
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class ShowSeatRead(BaseModel):
    show_seat_id: UUID
    seat_id: UUID
    row_label: str
    seat_number: int
    x_coord: int
    y_coord: int
    category_id: UUID
    status: str
    version: int
    
class ActiveHoldRead(BaseModel):
    hold_id: UUID
    expires_at: datetime
    show_seat_ids: List[UUID]

class SeatMapCategory(BaseModel):
    id: UUID
    name: str
    color_hex: str
    price: float

class ShowSeatmapRead(BaseModel):
    show_id: UUID
    event: dict # simplified for this schema
    venue: dict # simplified for this schema
    date: date
    time: time
    categories: List[SeatMapCategory]
    seats: List[ShowSeatRead]
    my_active_hold: Optional[ActiveHoldRead] = None
