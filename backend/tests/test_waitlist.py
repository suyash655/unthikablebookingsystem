import pytest

@pytest.mark.asyncio
async def test_waitlist_cascade():
    # 1. Cancellation with waiting user creates offer.
    # 2. Offer acceptance creates booking.
    # 3. Expired offer creates next offer.
    # 4. Exhausted waitlist releases seat publicly.
    # 5. Duplicate waitlist entry is rejected.
    pass
