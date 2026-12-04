# Ledgerly API

FastAPI + SQLAlchemy 2.0 + PostgreSQL. Routes are served under `/ledgerly/api`
(Swagger UI at `/ledgerly/api/docs`).

## Commands

```bash
uv sync                                   # install dependencies (creates .venv)
cp .env.example .env                      # local settings
uv run fastapi dev app/main.py            # dev server with reload on :8000
uv run pytest                             # tests (need Postgres; they empty the tables)
uv run ruff check . && uv run ruff format .   # lint + format
uv run alembic upgrade head               # apply migrations
uv run alembic revision --autogenerate -m "message"   # new migration from model changes
uv run python -m scripts.export_openapi   # write openapi.json for the front end
```

From the repository root, `make help` lists the same tasks. To keep your local data, point the
tests at another database: `TEST_DATABASE_URL=postgresql+psycopg://wallet:wallet@localhost:5432/wallet_test`.
The tests refuse to run against a host other than `localhost`.

## Endpoints

All under `/ledgerly/api`. Amounts are integer cents. Write endpoints accept an optional
`Idempotency-Key` header; a replayed answer carries `Idempotent-Replayed: true`.

| Method | Path | Success | Errors |
|---|---|---|---|
| `GET` | `/health`, `/health/db` | 200 | |
| `POST` | `/accounts` | 201 | 422 |
| `GET` | `/accounts/{id}` | 200 | 404 |
| `POST` | `/accounts/{id}/deposits` | 201 | 404, 422 |
| `POST` | `/accounts/{id}/withdrawals` | 201 | 404, 409 `insufficient_funds`, 422 |
| `POST` | `/transfers` | 201 | 404, 409, 422 `same_account_transfer` |
| `GET` | `/accounts/{id}/transactions?limit=20&before=<cursor>` | 200 | 404 |

Errors share one shape: `{"error": {"code": "insufficient_funds", "message": "..."}}`.
Validation errors keep FastAPI's default `422` body. A reused key with a different request
returns `422 idempotency_key_reused`.

## Layout

| Path | Responsibility |
|---|---|
| `app/main.py` | Builds the API and mounts it under `API_PREFIX` |
| `app/core/config.py` | Settings from environment variables |
| `app/core/errors.py` | Domain errors and their HTTP status/code |
| `app/db/` | Engine (`NullPool`), session-per-request dependency, ORM base |
| `app/models/` | SQLAlchemy models |
| `app/schemas/` | Pydantic request/response models |
| `app/repositories/` | Database access |
| `app/services/` | Business rules, transaction boundaries, idempotency |
| `app/routers/` | HTTP endpoints |
| `alembic/` | Migrations |
| `tests/` | pytest |

## Settings

| Variable | Default | Notes |
|---|---|---|
| `DATABASE_URL` | local Docker Postgres | `postgres://` URLs are converted to the psycopg driver |
| `API_PREFIX` | `/ledgerly/api` | Same path locally and in production |
| `CORS_ORIGINS` | `[]` | JSON list; only for a front end on another origin |
| `ENVIRONMENT` | `local` | |
