from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from sqlalchemy import select, update
from datetime import datetime, timedelta
import logging
import json

from app.core.config import settings
from app.core.database import async_session_maker
from app.core.redis import get_redis
from app.models.domain import SeatHold, HoldGroup, ShowSeat, WaitlistOffer, WaitlistEntry
from app.models.enums import HoldGroupStatus, SeatStatus, WaitlistOfferStatus, WaitlistEntryStatus, HoldSource

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()


async def sweep_expired_holds():
    """Release holds whose TTL has elapsed."""
    # Use naive UTC — SQLite stores naive datetimes
    now = datetime.utcnow()

    async with async_session_maker() as db:
        async with db.begin():
            stmt = (
                select(SeatHold)
                .join(HoldGroup)
                .where(SeatHold.released == False, SeatHold.expires_at <= now)
                .limit(500)
                .with_for_update(skip_locked=True)
            )
            result = await db.execute(stmt)
            expired_holds = result.scalars().all()

            if not expired_holds:
                return

            seat_ids = []
            hg_ids = set()
            for h in expired_holds:
                h.released = True
                seat_ids.append(h.show_seat_id)
                hg_ids.add(h.hold_group_id)

            if seat_ids:
                ss_stmt = (
                    select(ShowSeat)
                    .where(ShowSeat.id.in_(seat_ids), ShowSeat.status == SeatStatus.held)
                    .with_for_update(skip_locked=True)
                )
                for ss in (await db.execute(ss_stmt)).scalars():
                    ss.status = SeatStatus.available
                    ss.version += 1

            if hg_ids:
                hg_stmt = select(HoldGroup).where(HoldGroup.id.in_(hg_ids)).with_for_update()
                for hg in (await db.execute(hg_stmt)).scalars():
                    hg.status = HoldGroupStatus.expired

        # Clean up mock-redis keys — get the mock instance directly
        try:
            from app.core.redis_mock import mock_redis_instance
            for sid in seat_ids:
                await mock_redis_instance.delete(f"seat:hold:{sid}")
        except Exception as e:
            logger.debug(f"Redis cleanup skipped: {e}")

        logger.info(f"Sweep: released {len(seat_ids)} expired holds")


async def sweep_expired_waitlist_offers():
    """Expire overdue waitlist offers and cascade to next queued user."""
    now = datetime.utcnow()

    async with async_session_maker() as db:
        async with db.begin():
            stmt = (
                select(WaitlistOffer)
                .where(WaitlistOffer.status == WaitlistOfferStatus.pending, WaitlistOffer.expires_at <= now)
                .limit(100)
                .with_for_update(skip_locked=True)
            )
            expired_offers = (await db.execute(stmt)).scalars().all()
            if not expired_offers:
                return

            try:
                from app.core.redis_mock import mock_redis_instance as redis_client
            except Exception:
                redis_client = None

            for offer in expired_offers:
                offer.status = WaitlistOfferStatus.expired

                entry = await db.scalar(
                    select(WaitlistEntry).where(WaitlistEntry.id == offer.waitlist_entry_id).with_for_update()
                )
                entry.status = WaitlistEntryStatus.expired

                seat_hold = await db.scalar(
                    select(SeatHold)
                    .where(SeatHold.show_seat_id == offer.show_seat_id, SeatHold.released == False)
                    .with_for_update()
                )
                if seat_hold:
                    seat_hold.released = True
                    hg = await db.scalar(select(HoldGroup).where(HoldGroup.id == seat_hold.hold_group_id).with_for_update())
                    if hg:
                        hg.status = HoldGroupStatus.expired

                show_seat = await db.scalar(
                    select(ShowSeat).where(ShowSeat.id == offer.show_seat_id).with_for_update()
                )

                if redis_client:
                    await redis_client.delete(f"seat:hold:{show_seat.id}")

                # Try to cascade to next waiting user
                next_entry = await db.scalar(
                    select(WaitlistEntry)
                    .where(
                        WaitlistEntry.show_id == entry.show_id,
                        WaitlistEntry.category_id == entry.category_id,
                        WaitlistEntry.status == WaitlistEntryStatus.waiting,
                    )
                    .order_by(WaitlistEntry.joined_at.asc(), WaitlistEntry.id.asc())
                    .limit(1)
                    .with_for_update(skip_locked=True)
                )

                if next_entry:
                    offer_ttl = settings.WAITLIST_OFFER_TTL_SECONDS
                    expires_at = datetime.utcnow() + timedelta(seconds=offer_ttl)

                    next_entry.status = WaitlistEntryStatus.offered
                    new_offer = WaitlistOffer(
                        waitlist_entry_id=next_entry.id,
                        show_seat_id=show_seat.id,
                        expires_at=expires_at,
                    )
                    db.add(new_offer)

                    new_hg = HoldGroup(
                        show_id=entry.show_id,
                        customer_id=next_entry.customer_id,
                        source=HoldSource.waitlist_offer,
                        expires_at=expires_at,
                    )
                    db.add(new_hg)
                    await db.flush()

                    new_sh = SeatHold(
                        hold_group_id=new_hg.id,
                        show_seat_id=show_seat.id,
                        customer_id=next_entry.customer_id,
                        expires_at=expires_at,
                    )
                    db.add(new_sh)

                    if redis_client:
                        val = json.dumps({
                            "hold_group_id": str(new_hg.id),
                            "customer_id": str(next_entry.customer_id),
                            "show_seat_id": str(show_seat.id),
                        })
                        await redis_client.set(f"seat:hold:{show_seat.id}", val, nx=True, px=offer_ttl * 1000)
                else:
                    show_seat.status = SeatStatus.available
                    show_seat.version += 1


def start_scheduler():
    scheduler.add_job(
        sweep_expired_holds,
        trigger=IntervalTrigger(seconds=settings.SWEEP_INTERVAL_SECONDS),
        id="sweep_expired_holds",
        replace_existing=True,
    )
    scheduler.add_job(
        sweep_expired_waitlist_offers,
        trigger=IntervalTrigger(seconds=settings.SWEEP_INTERVAL_SECONDS),
        id="sweep_expired_waitlist_offers",
        replace_existing=True,
    )
    scheduler.start()
    logger.info("Scheduler started.")


def stop_scheduler():
    scheduler.shutdown()
    logger.info("Scheduler stopped.")
