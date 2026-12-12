"""Composition: build the FastAPI app from Settings. Nothing here runs at import time."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.application.demo_limits import WriteQuota
from app.infrastructure.db.engine import SessionFactory, build_engine, build_session_factory
from app.interfaces.http.errors import register_error_handlers
from app.interfaces.http.routers import accounts, health, maintenance, svg, transfers
from app.settings import Settings

API_VERSION = "0.3.0"


def build_api(settings: Settings, session_factory: SessionFactory) -> FastAPI:
    """The API itself. Routes are declared without any prefix ("/health")."""
    api = FastAPI(
        title=settings.app_name,
        version=API_VERSION,
        description=(
            "Accounts, deposits, withdrawals and transfers. Amounts are integer cents (USD). "
            'Every error has the shape {"error": {"code", "message"}}.'
        ),
    )
    api.state.session_factory = session_factory
    api.state.settings = settings
    api.state.write_quota = WriteQuota(settings.max_writes_per_hour)

    if settings.cors_origins:
        api.add_middleware(
            CORSMiddleware,
            allow_origins=settings.cors_origins,
            allow_methods=["*"],
            allow_headers=["*"],
            expose_headers=["Idempotent-Replayed"],
        )

    register_error_handlers(api)
    api.include_router(health.router)
    api.include_router(accounts.router)
    api.include_router(transfers.router)
    api.include_router(maintenance.router)
    api.include_router(svg.router)
    return api


def create_app(settings: Settings) -> FastAPI:
    """The ASGI app that Vercel (and `fastapi dev`) runs.

    It mounts the API under API_PREFIX, so the same URL works locally, through the lab proxy
    and in production. Mounting also gives Swagger UI the right openapi.json URL
    (/ledgerly/api/openapi.json) with no extra configuration.
    """
    engine = build_engine(settings)
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    app.state.engine = engine
    app.mount(settings.api_prefix, build_api(settings, build_session_factory(engine)))
    return app
