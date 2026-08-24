"""
Seed script — creates demo data for the Ticket Booking System.
Run from the backend/ directory:
    python scripts/seed.py
"""
import asyncio
import sys
import os

# Make sure app is importable
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from datetime import date, time, timedelta
from dotenv import load_dotenv

load_dotenv()

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy import select, text

from app.core.config import settings
from app.core.security import get_password_hash
from app.models.base import Base
from app.models.domain import (
    User, Venue, SeatCategory, Seat, Event, Show,
    ShowCategoryPricing, ShowSeat
)
from app.models.enums import UserRole, EventType, ShowStatus, SeatStatus


async def seed():
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as db:
        # ── Check if already seeded ──────────────────────────────────────
        existing = await db.scalar(select(User).where(User.email == "admin@seatline.dev"))
        if existing:
            print("✓ Already seeded — skipping.")
            await engine.dispose()
            return

        print("Seeding database…")

        # ── Users ────────────────────────────────────────────────────────
        admin = User(
            email="admin@seatline.dev",
            password_hash=get_password_hash("Admin1234!"),
            name="Admin User",
            role=UserRole.admin,
        )
        organiser = User(
            email="organiser@seatline.dev",
            password_hash=get_password_hash("Organiser1234!"),
            name="Event Organiser",
            role=UserRole.organiser,
        )
        customer1 = User(
            email="alice@example.com",
            password_hash=get_password_hash("Customer1234!"),
            name="Alice Chen",
            role=UserRole.customer,
        )
        customer2 = User(
            email="bob@example.com",
            password_hash=get_password_hash("Customer1234!"),
            name="Bob Martinez",
            role=UserRole.customer,
        )
        db.add_all([admin, organiser, customer1, customer2])
        await db.flush()
        print(f"  users: admin={admin.id}, organiser={organiser.id}")

        # ── Venues ───────────────────────────────────────────────────────
        arena = Venue(
            name="The Grand Arena",
            address="1 Arena Blvd, Downtown",
            created_by_admin_id=admin.id,
        )
        cinema = Venue(
            name="Starlight Cinema",
            address="42 Film Street, Midtown",
            created_by_admin_id=admin.id,
        )
        db.add_all([arena, cinema])
        await db.flush()
        print(f"  venues: arena={arena.id}, cinema={cinema.id}")

        # ── Categories: Arena ────────────────────────────────────────────
        cat_vip = SeatCategory(venue_id=arena.id, name="VIP", base_price=250.00, color_hex="#E8A33B")
        cat_gold = SeatCategory(venue_id=arena.id, name="Gold", base_price=150.00, color_hex="#C9A96E")
        cat_silver = SeatCategory(venue_id=arena.id, name="Silver", base_price=80.00, color_hex="#8A8375")
        cat_gen = SeatCategory(venue_id=arena.id, name="General", base_price=45.00, color_hex="#57534A")
        db.add_all([cat_vip, cat_gold, cat_silver, cat_gen])

        # ── Categories: Cinema ───────────────────────────────────────────
        cat_premium = SeatCategory(venue_id=cinema.id, name="Premium", base_price=25.00, color_hex="#E8A33B")
        cat_standard = SeatCategory(venue_id=cinema.id, name="Standard", base_price=15.00, color_hex="#57534A")
        db.add_all([cat_premium, cat_standard])
        await db.flush()

        # ── Seats: Arena (rows A-D: VIP, E-H: Gold, I-N: Silver, O-T: General) ──
        arena_seats = []
        config = [
            ("A", cat_vip.id, 20, 50, 24),
            ("B", cat_vip.id, 22, 50, 24),
            ("C", cat_gold.id, 24, 50, 24),
            ("D", cat_gold.id, 26, 50, 24),
            ("E", cat_gold.id, 28, 50, 24),
            ("F", cat_silver.id, 30, 50, 24),
            ("G", cat_silver.id, 32, 50, 24),
            ("H", cat_silver.id, 34, 50, 24),
            ("I", cat_silver.id, 36, 50, 24),
            ("J", cat_gen.id, 38, 50, 24),
            ("K", cat_gen.id, 40, 50, 24),
            ("L", cat_gen.id, 42, 50, 24),
        ]
        for row_label, cat_id, y, start_x, step in config:
            for i in range(20):
                arena_seats.append(Seat(
                    venue_id=arena.id,
                    category_id=cat_id,
                    row_label=row_label,
                    seat_number=i + 1,
                    x_coord=start_x + i * step,
                    y_coord=y * 10,
                ))
        db.add_all(arena_seats)

        # ── Seats: Cinema (rows A-F: Premium front, G-L: Standard back) ──
        cinema_seats = []
        cinema_config = [
            ("A", cat_premium.id, 10, 80, 28),
            ("B", cat_premium.id, 11, 80, 28),
            ("C", cat_premium.id, 12, 80, 28),
            ("D", cat_standard.id, 13, 80, 28),
            ("E", cat_standard.id, 14, 80, 28),
            ("F", cat_standard.id, 15, 80, 28),
            ("G", cat_standard.id, 16, 80, 28),
            ("H", cat_standard.id, 17, 80, 28),
        ]
        for row_label, cat_id, y, start_x, step in cinema_config:
            for i in range(14):
                cinema_seats.append(Seat(
                    venue_id=cinema.id,
                    category_id=cat_id,
                    row_label=row_label,
                    seat_number=i + 1,
                    x_coord=start_x + i * step,
                    y_coord=y * 10,
                ))
        db.add_all(cinema_seats)
        await db.flush()
        print(f"  seats: arena={len(arena_seats)}, cinema={len(cinema_seats)}")

        # ── Events ───────────────────────────────────────────────────────
        today = date.today()

        event_concert1 = Event(
            organiser_id=organiser.id,
            title="Neon Pulse World Tour",
            description="An electrifying night of synth-pop and light installations across two hours of non-stop performance.",
            type=EventType.concert,
            poster_url=None,
        )
        event_concert2 = Event(
            organiser_id=organiser.id,
            title="Jazz Under the Stars",
            description="A smooth evening of jazz with world-class musicians under an open-air amphitheatre sky.",
            type=EventType.concert,
            poster_url=None,
        )
        event_movie1 = Event(
            organiser_id=organiser.id,
            title="Interstellar Odyssey",
            description="A sci-fi epic exploring the boundaries of space, time, and human endurance. 4K IMAX screening.",
            type=EventType.movie,
            poster_url=None,
        )
        event_movie2 = Event(
            organiser_id=organiser.id,
            title="The Last Cartographer",
            description="A mystery thriller set in a near-future where maps are illegal and knowledge is power.",
            type=EventType.movie,
            poster_url=None,
        )
        event_concert3 = Event(
            organiser_id=organiser.id,
            title="Classic Symphonies: Beethoven Night",
            description="The city philharmonic performs Beethoven's complete symphonies across a grand three-hour concert.",
            type=EventType.concert,
            poster_url=None,
        )
        db.add_all([event_concert1, event_concert2, event_movie1, event_movie2, event_concert3])
        await db.flush()

        # ── Shows ────────────────────────────────────────────────────────
        shows_data = [
            (event_concert1, arena, today + timedelta(days=7), time(20, 0)),
            (event_concert1, arena, today + timedelta(days=8), time(20, 0)),
            (event_concert2, arena, today + timedelta(days=14), time(19, 30)),
            (event_movie1, cinema, today + timedelta(days=3), time(18, 0)),
            (event_movie1, cinema, today + timedelta(days=3), time(21, 0)),
            (event_movie2, cinema, today + timedelta(days=5), time(19, 0)),
            (event_concert3, arena, today + timedelta(days=21), time(18, 0)),
        ]
        all_shows = []
        for evt, venue, d, t in shows_data:
            s = Show(event_id=evt.id, venue_id=venue.id, date=d, time=t, status=ShowStatus.scheduled)
            all_shows.append((s, venue))
            db.add(s)
        await db.flush()

        # ── Show Pricing + ShowSeats ─────────────────────────────────────
        pricing_map = {
            arena.id: [
                (cat_vip, 1.0),
                (cat_gold, 1.0),
                (cat_silver, 1.0),
                (cat_gen, 1.0),
            ],
            cinema.id: [
                (cat_premium, 1.0),
                (cat_standard, 1.0),
            ],
        }
        all_seats_by_venue = {}
        for seat in arena_seats:
            all_seats_by_venue.setdefault(arena.id, []).append(seat)
        for seat in cinema_seats:
            all_seats_by_venue.setdefault(cinema.id, []).append(seat)

        total_show_seats = 0
        for show_obj, venue in all_shows:
            cats = pricing_map[venue.id]
            for cat, multiplier in cats:
                db.add(ShowCategoryPricing(
                    show_id=show_obj.id,
                    category_id=cat.id,
                    price=float(cat.base_price) * multiplier,
                ))
            seats = all_seats_by_venue.get(venue.id, [])
            for seat in seats:
                db.add(ShowSeat(
                    show_id=show_obj.id,
                    seat_id=seat.id,
                    status=SeatStatus.available,
                    version=0,
                ))
                total_show_seats += 1

        await db.commit()
        print(f"  events: 5 events, {len(all_shows)} shows, {total_show_seats} show_seats")
        print("✓ Seed complete.")
        print()
        print("  Demo accounts:")
        print("    admin@seatline.dev      / Admin1234!")
        print("    organiser@seatline.dev  / Organiser1234!")
        print("    alice@example.com       / Customer1234!")
        print("    bob@example.com         / Customer1234!")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed())
