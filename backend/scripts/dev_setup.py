"""
Simple development setup script that creates an SQLite database for local testing
without requiring Docker. Creates users with simple passwords.
"""
import asyncio
import os
import sys
from pathlib import Path

# Add the parent directory to the path so we can import app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from app.models.base import Base
from app.models.domain import *
from app.models.enums import *
from datetime import date, time, timedelta

# Use SQLite for development
DATABASE_URL = "sqlite+aiosqlite:///./tickets_dev.db"

async def setup():
    print("Setting up development database...")
    
    # Create engine and tables
    engine = create_async_engine(DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    
    print("✓ Tables created")
    
    # Create session and add seed data
    async_session = async_sessionmaker(engine, expire_on_commit=False)
    
    async with async_session() as db:
        # Users with simple password hashes for demo
        simple_hash = "$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW"  # "secret"
        
        admin = User(
            email="admin@seatline.dev",
            password_hash=simple_hash,
            name="Admin User",
            role=UserRole.admin,
        )
        organiser = User(
            email="organiser@seatline.dev", 
            password_hash=simple_hash,
            name="Event Organiser",
            role=UserRole.organiser,
        )
        customer = User(
            email="alice@example.com",
            password_hash=simple_hash,
            name="Alice Chen",
            role=UserRole.customer,
        )
        db.add_all([admin, organiser, customer])
        await db.flush()
        
        # Venue
        venue = Venue(
            name="Grand Theater",
            address="123 Main St, City",
            created_by_admin_id=admin.id,
        )
        db.add(venue)
        await db.flush()
        
        # Categories
        premium = SeatCategory(venue_id=venue.id, name="Premium", base_price=50.00, color_hex="#E8A33B")
        standard = SeatCategory(venue_id=venue.id, name="Standard", base_price=25.00, color_hex="#57534A")
        db.add_all([premium, standard])
        await db.flush()
        
        # Seats (simple 5x10 grid)
        seats = []
        for row_idx, row_label in enumerate(['A', 'B', 'C', 'D', 'E']):
            for seat_num in range(1, 11):
                category = premium if row_idx < 2 else standard
                seat = Seat(
                    venue_id=venue.id,
                    category_id=category.id,
                    row_label=row_label,
                    seat_number=seat_num,
                    x_coord=(seat_num - 1) * 30 + 50,
                    y_coord=row_idx * 25 + 100,
                )
                seats.append(seat)
        db.add_all(seats)
        await db.flush()
        
        # Event
        event = Event(
            organiser_id=organiser.id,
            title="Hamilton: An American Musical",
            description="The acclaimed Broadway musical about America's founding father.",
            type=EventType.concert,
            poster_url="https://images.unsplash.com/photo-1514320291840-2e0a9bf2a9ae?w=800&q=80",
        )
        db.add(event)
        await db.flush()
        
        # More events
        events_data = [
            {
                "title": "Dune: Part Two",
                "description": "Paul Atreides unites with Chani and the Fremen while seeking revenge against those who destroyed his family.",
                "type": EventType.movie,
                "poster_url": "https://images.unsplash.com/photo-1485846234645-a62644f84728?w=800&q=80"
            },
            {
                "title": "Oppenheimer",
                "description": "The story of American scientist J. Robert Oppenheimer and his role in the development of the atomic bomb.",
                "type": EventType.movie,
                "poster_url": "https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=800&q=80"
            },
            {
                "title": "Taylor Swift | The Eras Tour",
                "description": "Experience the entire Eras Tour concert film featuring every era from Taylor Swift's career.",
                "type": EventType.concert,
                "poster_url": "https://images.unsplash.com/photo-1470229722913-7c0e2dbbafd3?w=800&q=80"
            },
            {
                "title": "Inception",
                "description": "A thief who steals corporate secrets through dream-sharing technology is given the inverse task of planting an idea.",
                "type": EventType.movie,
                "poster_url": "https://images.unsplash.com/photo-1478720568477-152d9b164e26?w=800&q=80"
            },
            {
                "title": "Coldplay: Music of the Spheres",
                "description": "Join Coldplay on their spectacular Music of the Spheres world tour with stunning visuals and hits.",
                "type": EventType.concert,
                "poster_url": "https://images.unsplash.com/photo-1540039155733-5bb30b53aa14?w=800&q=80"
            },
            {
                "title": "Avatar: The Way of Water",
                "description": "Jake Sully and Ney'tiri have formed a family and are doing everything to stay together on Pandora.",
                "type": EventType.movie,
                "poster_url": "https://images.unsplash.com/photo-1536440136628-849c177e76a1?w=800&q=80"
            },
            {
                "title": "Beyoncé: Renaissance World Tour",
                "description": "Queen Bey brings the Renaissance album to life with an unforgettable live experience.",
                "type": EventType.concert,
                "poster_url": "https://images.unsplash.com/photo-1501281668745-f7f57925c3b4?w=800&q=80"
            },
            {
                "title": "The Batman",
                "description": "Batman ventures into Gotham City's underworld when a sadistic killer leaves behind a trail of cryptic clues.",
                "type": EventType.movie,
                "poster_url": "https://images.unsplash.com/photo-1509347528160-9a9e33742cdb?w=800&q=80"
            }
        ]
        
        for event_data in events_data:
            evt = Event(
                organiser_id=organiser.id,
                title=event_data["title"],
                description=event_data["description"],
                type=event_data["type"],
                poster_url=event_data["poster_url"]
            )
            db.add(evt)
        
        await db.flush()
        
        # Get all events to create shows for each
        from sqlalchemy import select as sql_select
        all_events = await db.execute(sql_select(Event))
        events_list = all_events.scalars().all()
        
        # Create shows for all events
        all_shows = []
        all_pricings = []
        all_show_seats = []
        
        for idx, evt in enumerate(events_list):
            show = Show(
                event_id=evt.id,
                venue_id=venue.id,
                date=date.today() + timedelta(days=7 + idx),  # Different dates
                time=time(19, 30) if evt.type == EventType.concert else time(14, 30),
                status=ShowStatus.scheduled,
            )
            db.add(show)
            await db.flush()  # Get show.id
            
            # Show pricing
            pricing = [
                ShowCategoryPricing(show_id=show.id, category_id=premium.id, price=60.00 if evt.type == EventType.concert else 15.00),
                ShowCategoryPricing(show_id=show.id, category_id=standard.id, price=30.00 if evt.type == EventType.concert else 10.00),
            ]
            all_pricings.extend(pricing)
            
            # Show seats
            for seat in seats:
                show_seat = ShowSeat(
                    show_id=show.id,
                    seat_id=seat.id,
                    status=SeatStatus.available,
                    version=0,
                )
                all_show_seats.append(show_seat)
            
            all_shows.append(show)
        
        db.add_all(all_pricings)
        db.add_all(all_show_seats)
        
        await db.commit()
    
    await engine.dispose()
    
    print("✓ Seed data created")
    print(f"✓ Created {len(events_list)} events with shows")
    print(f"✓ Total seats per show: {len(seats)}")
    print("\nDemo accounts (password: 'secret'):")
    print("  admin@seatline.dev")
    print("  organiser@seatline.dev")  
    print("  alice@example.com")
    print(f"\nDatabase: {DATABASE_URL}")
    print("\nFrontend: http://localhost:3000")
    print("Backend: http://localhost:8000")

if __name__ == "__main__":
    asyncio.run(setup())