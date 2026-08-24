from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Depends
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.core.config import settings
from app.core.database import get_db
from app.schemas.exceptions import APIException, ErrorEnvelope, ErrorBody
from app.api.auth import router as auth_router
from app.api.admin import router as admin_router
from app.api.events import router as events_router
from app.api.holds import router as holds_router
from app.api.bookings import router as bookings_router
from app.api.websocket import router as ws_router
from app.api.waitlist import router as waitlist_router
from app.workers.scheduler import start_scheduler, stop_scheduler
from app.websocket.manager import start_ws_manager, stop_ws_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    start_scheduler()
    start_ws_manager()
    yield
    stop_scheduler()
    await stop_ws_manager()


app = FastAPI(
    title="Ticket Booking System",
    description="Production-grade ticket booking platform API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_BASE_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(APIException)
async def api_exception_handler(request: Request, exc: APIException):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorEnvelope(
            error=ErrorBody(code=exc.code, message=exc.message, details=exc.details)
        ).model_dump(exclude_none=True),
    )


@app.get("/health")
async def health_check(db: AsyncSession = Depends(get_db)):
    from app.core.redis import redis_pool
    import redis.asyncio as aioredis
    from app.workers.scheduler import scheduler as apscheduler

    db_status = "ok"
    redis_status = "ok"

    try:
        await db.execute(text("SELECT 1"))
    except Exception:
        db_status = "error"

    try:
        if settings.APP_ENV == "development":
            # For development, assume Redis is ok since we use mock
            redis_status = "ok (mock)"
        else:
            r = aioredis.Redis(connection_pool=redis_pool)
            await r.ping()
            await r.aclose()
    except Exception:
        redis_status = "error"

    scheduler_status = "ok" if apscheduler.running else "stopped"
    overall = "ok" if db_status == "ok" and redis_status.startswith("ok") else "degraded"

    return {
        "status": overall,
        "database": db_status,
        "redis": redis_status,
        "scheduler": scheduler_status,
    }


app.include_router(auth_router, prefix="/auth", tags=["auth"])
app.include_router(admin_router, prefix="/admin", tags=["admin"])
app.include_router(events_router, tags=["events"])
app.include_router(holds_router, tags=["holds"])
app.include_router(bookings_router, tags=["bookings"])
app.include_router(waitlist_router, tags=["waitlist"])
app.include_router(ws_router, tags=["websocket"])
