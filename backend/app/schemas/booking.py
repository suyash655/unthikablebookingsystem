from pydantic import BaseModel
from typing import List
from uuid import UUID
from datetime import datetime, date, time
from app.models.enums import BookingStatus

class BookingCreate(BaseModel):
    hold_id: UUID

class BookingSeatDetail(BaseModel):
    show_seat_id: UUID
    seat_label: str
    category: str
    price_paid: float

class BookingRead(BaseModel):
    booking_id: UUID
    booking_reference: UUID
    show_id: UUID
    event_title: str
    venue_name: str
    date: date
    time: time
    status: BookingStatus
    total_amount: float
    seats: List[BookingSeatDetail]

class VerifyBookingResponse(BaseModel):
    valid: bool
    booking_reference: UUID
    status: BookingStatus
    event_title: str
    show_date: date
    show_time: time
    venue_name: str
    seats: List[str]
