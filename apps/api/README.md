# Mini Wallet API

FastAPI + SQLAlchemy 2.0 + PostgreSQL. Routes are served under `/wallet/api`
(Swagger UI at `/wallet/api/docs`).

## Commands

```bash
uv sync                                   # install dependencies (creates .venv)
cp .env.example .env                      # local settings
uv run fastapi dev app/main.py            # dev server with reload on :8000
uv run pytest                             # tests
uv run ruff check . && uv run ruff format .   # lint + format
uv run alembic upgrade head               # apply migrations
uv run alembic revision --autogenerate -m "message"   # new migration from model changes
uv run python -m scripts.export_openapi   # write openapi.json for the front end
```

From the repository root, `make help` lists the same tasks.

## Layout

| Path | Responsibility |
|---|---|
| `app/main.py` | Builds the API and mounts it under `API_PREFIX` |
| `app/core/config.py` | Settings from environment variables |
| `app/db/` | Engine (`NullPool`), session-per-request dependency, ORM base |
| `app/models/` | SQLAlchemy models |
| `app/schemas/` | Pydantic request/response models |
| `app/repositories/` | Database access |
| `app/services/` | Business rules and transaction boundaries |
| `app/routers/` | HTTP endpoints |
| `alembic/` | Migrations |
| `tests/` | pytest |

## Settings

| Variable | Default | Notes |
|---|---|---|
| `DATABASE_URL` | local Docker Postgres | `postgres://` URLs are converted to the psycopg driver |
| `API_PREFIX` | `/wallet/api` | Same path locally and in production |
| `CORS_ORIGINS` | `[]` | JSON list; only for a front end on another origin |
| `ENVIRONMENT` | `local` | |
