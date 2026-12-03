from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.routers import health

settings = get_settings()

# The API itself. Routes are declared without any prefix ("/health").
api = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Accounts, deposits, withdrawals and transfers. Amounts are integer cents.",
)

if settings.cors_origins:
    api.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )

api.include_router(health.router)

# The ASGI app that Vercel (and `fastapi dev`) runs: it mounts the API under API_PREFIX, so the
# same URL works locally, through the lab proxy and in production. Mounting also gives Swagger UI
# the right openapi.json URL (/wallet/api/openapi.json) with no extra configuration.
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app.mount(settings.api_prefix, api)
