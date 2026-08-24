from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    APP_ENV: str = "development"
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    ACCESS_TOKEN_TTL_MINUTES: int = 15
    REFRESH_TOKEN_TTL_DAYS: int = 7

    # Use SQLite for development when no DATABASE_URL is provided
    DATABASE_URL: str = "sqlite+aiosqlite:///./tickets_dev.db"
    # For Redis, we'll use a mock in development
    REDIS_URL: str = "redis://localhost:6379/0"

    SEAT_HOLD_TTL_SECONDS: int = 600
    WAITLIST_OFFER_TTL_SECONDS: int = 900
    SWEEP_INTERVAL_SECONDS: int = 15

    EMAIL_PROVIDER: str = "resend"
    EMAIL_API_KEY: str = ""
    EMAIL_FROM: str = "tickets@seatline.dev"

    FRONTEND_BASE_URL: str = "http://localhost:3000"
    RATE_LIMIT_ENABLED: bool = True
    MAX_SEATS_PER_HOLD: int = 6

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()
