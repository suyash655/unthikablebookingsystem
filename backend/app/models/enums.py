import enum
import uuid
from datetime import datetime, date, time
from typing import Optional, List
from sqlalchemy import (
    Column, Integer, String, Boolean, DateTime, Date, Time, Numeric, ForeignKey, Enum as SqlaEnum, UniqueConstraint, Index, text
)
from sqlalchemy.orm import mapped_column, Mapped, relationship
from sqlalchemy.dialects.postgresql import UUID

from app.models.base import Base

class UserRole(str, enum.Enum):
    customer = 'customer'
    organiser = 'organiser'
    admin = 'admin'

class EventType(str, enum.Enum):
    movie = 'movie'
    concert = 'concert'

class ShowStatus(str, enum.Enum):
    scheduled = 'scheduled'
    completed = 'completed'
    cancelled = 'cancelled'

class SeatStatus(str, enum.Enum):
    available = 'available'
    held = 'held'
    booked = 'booked'

class BookingStatus(str, enum.Enum):
    confirmed = 'confirmed'
    cancelled = 'cancelled'

class WaitlistEntryStatus(str, enum.Enum):
    waiting = 'waiting'
    offered = 'offered'
    expired = 'expired'
    converted = 'converted'

class WaitlistOfferStatus(str, enum.Enum):
    pending = 'pending'
    accepted = 'accepted'
    expired = 'expired'

class HoldSource(str, enum.Enum):
    customer = 'customer'
    waitlist_offer = 'waitlist_offer'

class HoldGroupStatus(str, enum.Enum):
    active = 'active'
    released = 'released'
    expired = 'expired'
    converted = 'converted'
