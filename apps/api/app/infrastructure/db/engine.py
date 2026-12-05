from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import NullPool

from app.settings import Settings

SessionFactory = sessionmaker[Session]


def build_engine(settings: Settings) -> Engine:
    """Create the engine. Nothing connects until the first query.

    NullPool: on serverless (Vercel Functions) an instance may be frozen or dropped at any time,
    so connections aren't kept between requests. Neon's *pooled* connection string (PgBouncer)
    pools on the database side instead. prepare_threshold=None turns off psycopg's automatic
    server-side prepared statements, which don't mix with PgBouncer in transaction mode.
    """
    return create_engine(
        settings.database_url,
        poolclass=NullPool,
        connect_args={"prepare_threshold": None},
    )


def build_session_factory(engine: Engine) -> SessionFactory:
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
