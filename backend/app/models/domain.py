import uuid
from datetime import datetime, date, time
from sqlalchemy import (
    Column, Integer, String, Boolean, DateTime, Date, Time, Numeric, ForeignKey, UniqueConstraint, Index, text, CheckConstraint
)
from sqlalchemy.orm import mapped_column, Mapped, relationship
from sqlalchemy.dialects.postgresql import UUID, ENUM

from app.models.base import Base
from app.models.enums import (
    UserRole, EventType, ShowStatus, SeatStatus, BookingStatus,
    WaitlistEntryStatus, WaitlistOfferStatus, HoldSource, HoldGroupStatus
)

class User(Base):
    __tablename__ = 'users'
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String, nullable=False)
    role: Mapped[UserRole] = mapped_column(ENUM(UserRole, name="user_role", create_type=False), nullable=False, default=UserRole.customer)
    name: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=datetime.now)

class Venue(Base):
    __tablename__ = 'venues'
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String, nullable=False)
    address: Mapped[str] = mapped_column(String, nullable=False)
    created_by_admin_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('users.id'), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=datetime.now)

class SeatCategory(Base):
    __tablename__ = 'seat_categories'
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    venue_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('venues.id', ondelete='CASCADE'), nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    base_price: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    color_hex: Mapped[str] = mapped_column(String, nullable=False)
    
    __table_args__ = (
        UniqueConstraint('venue_id', 'name', name='uq_venue_category_name'),
        CheckConstraint('base_price >= 0', name='chk_base_price_positive'),
    )

class Seat(Base):
    __tablename__ = 'seats'
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    venue_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('venues.id', ondelete='CASCADE'), nullable=False)
    category_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('seat_categories.id'), nullable=False)
    row_label: Mapped[str] = mapped_column(String, nullable=False)
    seat_number: Mapped[int] = mapped_column(Integer, nullable=False)
    x_coord: Mapped[int] = mapped_column(Integer, nullable=False)
    y_coord: Mapped[int] = mapped_column(Integer, nullable=False)
    
    __table_args__ = (
        UniqueConstraint('venue_id', 'row_label', 'seat_number', name='uq_venue_seat'),
    )

class Event(Base):
    __tablename__ = 'events'
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organiser_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('users.id'), nullable=False)
    title: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str] = mapped_column(String, nullable=True)
    type: Mapped[EventType] = mapped_column(ENUM(EventType, name="event_type", create_type=False), nullable=False)
    poster_url: Mapped[str] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=datetime.now)

class Show(Base):
    __tablename__ = 'shows'
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('events.id', ondelete='CASCADE'), nullable=False)
    venue_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('venues.id'), nullable=False)
    date: Mapped[date] = mapped_column(Date, nullable=False)
    time: Mapped[time] = mapped_column(Time, nullable=False)
    status: Mapped[ShowStatus] = mapped_column(ENUM(ShowStatus, name="show_status", create_type=False), nullable=False, default=ShowStatus.scheduled)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=datetime.now)

class ShowCategoryPricing(Base):
    __tablename__ = 'show_category_pricing'
    show_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('shows.id', ondelete='CASCADE'), primary_key=True)
    category_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('seat_categories.id', ondelete='CASCADE'), primary_key=True)
    price: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)

    __table_args__ = (
        CheckConstraint('price >= 0', name='chk_show_cat_price_positive'),
    )

class ShowSeat(Base):
    __tablename__ = 'show_seats'
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    show_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('shows.id', ondelete='CASCADE'), nullable=False)
    seat_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('seats.id'), nullable=False)
    status: Mapped[SeatStatus] = mapped_column(ENUM(SeatStatus, name="seat_status", create_type=False), nullable=False, default=SeatStatus.available)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    __table_args__ = (
        UniqueConstraint('show_id', 'seat_id', name='uq_show_seat'),
        Index('idx_show_seats_show_status', 'show_id', 'status'),
    )

class HoldGroup(Base):
    __tablename__ = 'hold_groups'
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    show_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('shows.id'), nullable=False)
    customer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('users.id'), nullable=False)
    source: Mapped[HoldSource] = mapped_column(ENUM(HoldSource, name="hold_source", create_type=False), nullable=False)
    status: Mapped[HoldGroupStatus] = mapped_column(ENUM(HoldGroupStatus, name="hold_group_status", create_type=False), nullable=False, default=HoldGroupStatus.active)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=datetime.now)

class SeatHold(Base):
    __tablename__ = 'seat_holds'
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    hold_group_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('hold_groups.id', ondelete='CASCADE'), nullable=False)
    show_seat_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('show_seats.id'), nullable=False)
    customer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('users.id'), nullable=False)
    held_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=datetime.now)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    released: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    __table_args__ = (
        # NOTE: Partial unique index is PostgreSQL-specific.
        # For SQLite we skip the partial unique and rely on application-level
        # checks (Redis NX lock + SELECT FOR UPDATE) to prevent double-holds.
        Index('idx_seat_holds_show_seat', 'show_seat_id'),
        Index('idx_seat_holds_expires', 'expires_at'),
    )

class Booking(Base):
    __tablename__ = 'bookings'
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    customer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('users.id'), nullable=False)
    show_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('shows.id'), nullable=False)
    booking_reference: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), unique=True, nullable=False, default=uuid.uuid4)
    status: Mapped[BookingStatus] = mapped_column(ENUM(BookingStatus, name="booking_status", create_type=False), nullable=False, default=BookingStatus.confirmed)
    total_amount: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=datetime.now)

    __table_args__ = (
        CheckConstraint('total_amount >= 0', name='chk_booking_total_amount_positive'),
    )

class BookingSeat(Base):
    __tablename__ = 'booking_seats'
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    booking_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('bookings.id', ondelete='CASCADE'), nullable=False)
    show_seat_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('show_seats.id'), nullable=False)
    price_paid: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    __table_args__ = (
        CheckConstraint('price_paid >= 0', name='chk_booking_seat_price_positive'),
        # Partial unique index (PostgreSQL only) — omitted for SQLite compatibility.
        # Double-booking is prevented by the ShowSeat status check and row-level locks.
        Index('idx_booking_seats_show_seat', 'show_seat_id'),
    )

class WaitlistEntry(Base):
    __tablename__ = 'waitlist_entries'
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    show_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('shows.id'), nullable=False)
    category_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('seat_categories.id'), nullable=False)
    customer_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('users.id'), nullable=False)
    joined_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=datetime.now)
    status: Mapped[WaitlistEntryStatus] = mapped_column(ENUM(WaitlistEntryStatus, name="waitlist_entry_status", create_type=False), nullable=False, default=WaitlistEntryStatus.waiting)

    __table_args__ = (
        # Partial unique index is PostgreSQL-only — omitted for SQLite.
        Index('idx_waitlist_active_entry', 'show_id', 'category_id', 'customer_id'),
        Index('idx_waitlist_entries_queue', 'show_id', 'category_id', 'joined_at'),
    )

class WaitlistOffer(Base):
    __tablename__ = 'waitlist_offers'
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    waitlist_entry_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('waitlist_entries.id'), nullable=False)
    show_seat_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('show_seats.id'), nullable=False)
    offered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=datetime.now)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[WaitlistOfferStatus] = mapped_column(ENUM(WaitlistOfferStatus, name="waitlist_offer_status", create_type=False), nullable=False, default=WaitlistOfferStatus.pending)

    __table_args__ = (
        # Partial unique index is PostgreSQL-only — omitted for SQLite.
        Index('idx_waitlist_offer_entry', 'waitlist_entry_id'),
        Index('idx_waitlist_offers_expires', 'expires_at'),
    )

class RefreshToken(Base):
    __tablename__ = 'refresh_tokens'
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('users.id'), nullable=False)
    token_hash: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    family_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=datetime.now)
