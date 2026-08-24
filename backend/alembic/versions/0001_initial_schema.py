"""Initial schema

Revision ID: 0001
Revises:
Create Date: 2026-08-23

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '0001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create enum types first
    op.execute("CREATE TYPE user_role AS ENUM ('customer', 'organiser', 'admin')")
    op.execute("CREATE TYPE event_type AS ENUM ('movie', 'concert')")
    op.execute("CREATE TYPE show_status AS ENUM ('scheduled', 'completed', 'cancelled')")
    op.execute("CREATE TYPE seat_status AS ENUM ('available', 'held', 'booked')")
    op.execute("CREATE TYPE booking_status AS ENUM ('confirmed', 'cancelled')")
    op.execute("CREATE TYPE waitlist_entry_status AS ENUM ('waiting', 'offered', 'expired', 'converted')")
    op.execute("CREATE TYPE waitlist_offer_status AS ENUM ('pending', 'accepted', 'expired')")
    op.execute("CREATE TYPE hold_source AS ENUM ('customer', 'waitlist_offer')")
    op.execute("CREATE TYPE hold_group_status AS ENUM ('active', 'released', 'expired', 'converted')")

    # users
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column('email', sa.String(), nullable=False),
        sa.Column('password_hash', sa.String(), nullable=False),
        sa.Column('role', sa.Enum('customer', 'organiser', 'admin', name='user_role', create_type=False), nullable=False, server_default='customer'),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.UniqueConstraint('email', name='uq_users_email'),
    )

    # venues
    op.create_table(
        'venues',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('address', sa.String(), nullable=False),
        sa.Column('created_by_admin_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
    )

    # seat_categories
    op.create_table(
        'seat_categories',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column('venue_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('venues.id', ondelete='CASCADE'), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('base_price', sa.Numeric(12, 2), nullable=False),
        sa.Column('color_hex', sa.String(), nullable=False),
        sa.UniqueConstraint('venue_id', 'name', name='uq_venue_category_name'),
        sa.CheckConstraint('base_price >= 0', name='chk_base_price_positive'),
    )

    # seats
    op.create_table(
        'seats',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column('venue_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('venues.id', ondelete='CASCADE'), nullable=False),
        sa.Column('category_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('seat_categories.id'), nullable=False),
        sa.Column('row_label', sa.String(), nullable=False),
        sa.Column('seat_number', sa.Integer(), nullable=False),
        sa.Column('x_coord', sa.Integer(), nullable=False),
        sa.Column('y_coord', sa.Integer(), nullable=False),
        sa.UniqueConstraint('venue_id', 'row_label', 'seat_number', name='uq_venue_seat'),
    )

    # events
    op.create_table(
        'events',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column('organiser_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('title', sa.String(), nullable=False),
        sa.Column('description', sa.String(), nullable=True),
        sa.Column('type', sa.Enum('movie', 'concert', name='event_type', create_type=False), nullable=False),
        sa.Column('poster_url', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
    )

    # shows
    op.create_table(
        'shows',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column('event_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('events.id', ondelete='CASCADE'), nullable=False),
        sa.Column('venue_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('venues.id'), nullable=False),
        sa.Column('date', sa.Date(), nullable=False),
        sa.Column('time', sa.Time(), nullable=False),
        sa.Column('status', sa.Enum('scheduled', 'completed', 'cancelled', name='show_status', create_type=False), nullable=False, server_default='scheduled'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
    )

    # show_category_pricing
    op.create_table(
        'show_category_pricing',
        sa.Column('show_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('shows.id', ondelete='CASCADE'), primary_key=True),
        sa.Column('category_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('seat_categories.id', ondelete='CASCADE'), primary_key=True),
        sa.Column('price', sa.Numeric(12, 2), nullable=False),
        sa.CheckConstraint('price >= 0', name='chk_show_cat_price_positive'),
    )

    # show_seats
    op.create_table(
        'show_seats',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column('show_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('shows.id', ondelete='CASCADE'), nullable=False),
        sa.Column('seat_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('seats.id'), nullable=False),
        sa.Column('status', sa.Enum('available', 'held', 'booked', name='seat_status', create_type=False), nullable=False, server_default='available'),
        sa.Column('version', sa.Integer(), nullable=False, server_default='0'),
        sa.UniqueConstraint('show_id', 'seat_id', name='uq_show_seat'),
    )
    op.create_index('idx_show_seats_show_status', 'show_seats', ['show_id', 'status'])

    # hold_groups
    op.create_table(
        'hold_groups',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column('show_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('shows.id'), nullable=False),
        sa.Column('customer_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('source', sa.Enum('customer', 'waitlist_offer', name='hold_source', create_type=False), nullable=False),
        sa.Column('status', sa.Enum('active', 'released', 'expired', 'converted', name='hold_group_status', create_type=False), nullable=False, server_default='active'),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
    )

    # seat_holds
    op.create_table(
        'seat_holds',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column('hold_group_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('hold_groups.id', ondelete='CASCADE'), nullable=False),
        sa.Column('show_seat_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('show_seats.id'), nullable=False),
        sa.Column('customer_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('held_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('released', sa.Boolean(), nullable=False, server_default='false'),
    )
    op.create_index('uq_seat_holds_active', 'seat_holds', ['show_seat_id'], unique=True, postgresql_where=sa.text("released = false"))
    op.create_index('idx_seat_holds_expires', 'seat_holds', ['expires_at'], postgresql_where=sa.text("released = false"))

    # bookings
    op.create_table(
        'bookings',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column('customer_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('show_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('shows.id'), nullable=False),
        sa.Column('booking_reference', postgresql.UUID(as_uuid=True), nullable=False, unique=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column('status', sa.Enum('confirmed', 'cancelled', name='booking_status', create_type=False), nullable=False, server_default='confirmed'),
        sa.Column('total_amount', sa.Numeric(12, 2), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.CheckConstraint('total_amount >= 0', name='chk_booking_total_amount_positive'),
    )

    # booking_seats
    op.create_table(
        'booking_seats',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column('booking_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('bookings.id', ondelete='CASCADE'), nullable=False),
        sa.Column('show_seat_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('show_seats.id'), nullable=False),
        sa.Column('price_paid', sa.Numeric(12, 2), nullable=False),
        sa.Column('active', sa.Boolean(), nullable=False, server_default='true'),
        sa.CheckConstraint('price_paid >= 0', name='chk_booking_seat_price_positive'),
    )
    op.create_index('uq_booking_seats_active', 'booking_seats', ['show_seat_id'], unique=True, postgresql_where=sa.text("active = true"))

    # waitlist_entries
    op.create_table(
        'waitlist_entries',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column('show_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('shows.id'), nullable=False),
        sa.Column('category_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('seat_categories.id'), nullable=False),
        sa.Column('customer_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('joined_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column('status', sa.Enum('waiting', 'offered', 'expired', 'converted', name='waitlist_entry_status', create_type=False), nullable=False, server_default='waiting'),
    )
    op.create_index('uq_waitlist_active_entry', 'waitlist_entries', ['show_id', 'category_id', 'customer_id'], unique=True, postgresql_where=sa.text("status in ('waiting', 'offered')"))
    op.create_index('idx_waitlist_entries_queue', 'waitlist_entries', ['show_id', 'category_id', 'joined_at'])

    # waitlist_offers
    op.create_table(
        'waitlist_offers',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column('waitlist_entry_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('waitlist_entries.id'), nullable=False),
        sa.Column('show_seat_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('show_seats.id'), nullable=False),
        sa.Column('offered_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('status', sa.Enum('pending', 'accepted', 'expired', name='waitlist_offer_status', create_type=False), nullable=False, server_default='pending'),
    )
    op.create_index('uq_waitlist_offer_pending', 'waitlist_offers', ['waitlist_entry_id'], unique=True, postgresql_where=sa.text("status = 'pending'"))
    op.create_index('idx_waitlist_offers_expires', 'waitlist_offers', ['expires_at'], postgresql_where=sa.text("status = 'pending'"))

    # refresh_tokens
    op.create_table(
        'refresh_tokens',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('token_hash', sa.String(), nullable=False, unique=True),
        sa.Column('family_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('revoked_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
    )


def downgrade() -> None:
    op.drop_table('refresh_tokens')
    op.drop_table('waitlist_offers')
    op.drop_table('waitlist_entries')
    op.drop_table('booking_seats')
    op.drop_table('bookings')
    op.drop_table('seat_holds')
    op.drop_table('hold_groups')
    op.drop_table('show_seats')
    op.drop_table('show_category_pricing')
    op.drop_table('shows')
    op.drop_table('events')
    op.drop_table('seats')
    op.drop_table('seat_categories')
    op.drop_table('venues')
    op.drop_table('users')

    op.execute("DROP TYPE IF EXISTS hold_group_status")
    op.execute("DROP TYPE IF EXISTS hold_source")
    op.execute("DROP TYPE IF EXISTS waitlist_offer_status")
    op.execute("DROP TYPE IF EXISTS waitlist_entry_status")
    op.execute("DROP TYPE IF EXISTS booking_status")
    op.execute("DROP TYPE IF EXISTS seat_status")
    op.execute("DROP TYPE IF EXISTS show_status")
    op.execute("DROP TYPE IF EXISTS event_type")
    op.execute("DROP TYPE IF EXISTS user_role")
