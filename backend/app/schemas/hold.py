from pydantic import BaseModel
from typing import List
from uuid import UUID
from datetime import datetime

class HoldCreate(BaseModel):
    seat_ids: List[UUID]

class HoldSeatDetail(BaseModel):
    show_seat_id: UUID
    seat_label: str
    category: str
    price: float

class HoldRead(BaseModel):
    hold_id: UUID
    show_id: UUID
    expires_at: datetime
    ttl_seconds: int
    seats: List[HoldSeatDetail]
    total_amount: float
