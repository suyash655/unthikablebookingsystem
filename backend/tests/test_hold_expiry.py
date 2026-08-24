import pytest
import asyncio
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_hold_expiry():
    # 1. Create a hold with a very short TTL using mocked settings.
    # 2. Wait for TTL to expire.
    # 3. Trigger or wait for the sweep job.
    # 4. Assert the seat status is 'available'.
    # 5. Assert the expired hold cannot be booked.
    pass
