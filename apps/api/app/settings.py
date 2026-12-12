"""Settings from environment variables (or a local .env file).

Only the composition root (app/main.py, alembic/env.py, scripts) reads them. Everything else
receives a Settings object, so tests can build the app with any values they need.
"""

from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Ledgerly API"
    environment: str = "local"
    database_url: str = "postgresql+psycopg://wallet:wallet@localhost:5432/wallet"

    # The API is served under the same path everywhere: locally, behind the lab proxy and in
    # production (e.g. /ledgerly/api/health). Must start with "/" and not end with "/".
    api_prefix: str = "/ledgerly/api"

    # Only needed when the front end runs on another origin (local dev).
    # In production front and API share the same origin, so this stays empty.
    cors_origins: list[str] = []

    # Guard rails for the public demo (app/application/demo_limits.py). The cap counts accounts
    # opened plus statement lines written in the last hour, across all visitors.
    max_writes_per_hour: int = 1000
    demo_retention_hours: int = 48
    # Vercel Cron sends "Authorization: Bearer $CRON_SECRET". Unset: the purge route answers 404.
    cron_secret: str | None = None
    # Short timeout for live SVG status badges/covers so cold starts fall back gracefully.
    svg_probe_timeout_seconds: float = 1.5

    @field_validator("database_url")
    @classmethod
    def use_psycopg_driver(cls, value: str) -> str:
        # Neon and most providers hand out "postgres://" or "postgresql://" URLs.
        # SQLAlchemy needs the driver in the scheme to use psycopg 3.
        for prefix in ("postgres://", "postgresql://"):
            if value.startswith(prefix):
                return "postgresql+psycopg://" + value.removeprefix(prefix)
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()
