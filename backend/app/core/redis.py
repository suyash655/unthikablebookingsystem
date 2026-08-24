import redis.asyncio as redis
from app.core.config import settings

# Create a connection pool
redis_pool = redis.ConnectionPool.from_url(
    settings.REDIS_URL,
    decode_responses=True
)

async def get_redis():
    # Use mock Redis for development if Redis server is not available
    if settings.APP_ENV == "development":
        try:
            client = redis.Redis(connection_pool=redis_pool)
            await client.ping()
            yield client
            await client.close()
        except Exception:
            # Fallback to mock Redis
            from app.core.redis_mock import get_mock_redis
            async for mock_client in get_mock_redis():
                yield mock_client
    else:
        client = redis.Redis(connection_pool=redis_pool)
        try:
            yield client
        finally:
            await client.close()
