from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import NullPool

from app.core.config import get_settings

settings = get_settings()

# NullPool: on serverless (Vercel Functions) an instance may be frozen or dropped at any
# time, so we don't hold connections between requests. Neon's *pooled* connection string
# (PgBouncer) does the pooling on the database side instead.
# prepare_threshold=None turns off psycopg's automatic server-side prepared statements,
# which don't mix well with PgBouncer in transaction mode.
engine = create_engine(
    settings.database_url,
    poolclass=NullPool,
    connect_args={"prepare_threshold": None},
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_session() -> Iterator[Session]:
    """FastAPI dependency: one database session per request, always closed at the end."""
    with SessionLocal() as session:
        yield session
