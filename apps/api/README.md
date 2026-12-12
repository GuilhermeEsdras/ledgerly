<a id="top"></a>

# Ledgerly API

[← Root README](../../README.md) · [Web README →](../web/README.md) · [Architecture](../../docs/en/ARCHITECTURE.md) · [Decisions](../../docs/en/DECISIONS.md)

FastAPI + SQLAlchemy 2.0 + PostgreSQL. Routes are served under `/ledgerly/api`
(Swagger UI at `/ledgerly/api/docs`).

## Table of Contents

- [Commands](#commands)
- [Endpoints](#endpoints)
- [Dynamic SVG Endpoints](#dynamic-svg-endpoints)
- [Layout](#layout)
- [Settings](#settings)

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
| `GET` | `/accounts?ids=<id>&ids=<id>` (up to 50) | 200 | 422 |
| `GET` | `/accounts/{id}` | 200 | 404 |
| `POST` | `/accounts/{id}/deposits` | 201 | 404, 422 |
| `POST` | `/accounts/{id}/withdrawals` | 201 | 404, 409 `insufficient_funds`, 422 |
| `POST` | `/transfers` | 201 | 404, 409, 422 `same_account_transfer` |
| `GET` | `/accounts/{id}/transactions?limit=20&before=<cursor>` | 200 | 404 |

Every error, validation included, shares one shape:
`{"error": {"code": "insufficient_funds", "message": "..."}}`. Validation errors use the code
`validation_error` and add `fields: [{"field": "body.amount_cents", "message": "..."}]`. The codes
are an enum in the OpenAPI schema (`ErrorCode`). A reused key with a different request returns
`422 idempotency_key_reused`. `GET /accounts?ids=` leaves unknown ids out instead of failing.

## Dynamic SVG Endpoints

Declared in `app/interfaces/http/routers/svg.py` with `include_in_schema=False`, so they do not
appear in `openapi.json` or affect generated frontend types. Each route returns
`image/svg+xml; charset=utf-8` with `X-Content-Type-Options: nosniff` and
`Cache-Control: public, max-age=30, s-maxage=30, stale-while-revalidate=60`.

| Method | Path | Query params | Behavior |
|---|---|---|---|
| `GET` | `/svg/cover` | `theme=dark\|light`, `lang=en\|pt-BR\|es` | Animated cover banner with live API + PostgreSQL telemetry |
| `GET` | `/svg/badge/status` | `theme=dark\|light`, `lang=en\|pt-BR\|es` | Compact live status badge (`online`, `warming`, `degraded`) |
| `GET` | `/svg/badge/invariants` | `theme=dark\|light`, `lang=en\|pt-BR\|es` | Compact summary badge of core ledger invariants |

## Layout

Clean Architecture: each ring imports only from the rings inside it. More in
[Architecture](../../docs/en/ARCHITECTURE.md).

| Path | Responsibility |
|---|---|
| `app/domain/` | `Money`, `Account`, `Transaction`, `transfer()`, `ErrorCode` and domain errors. Plain Python |
| `app/application/ports.py` | Repository, idempotency store and unit-of-work interfaces (`typing.Protocol`) |
| `app/application/use_cases/` | OpenAccount, GetAccount(s), Deposit, Withdraw, Transfer, ListStatement |
| `app/application/idempotency.py` | `run_idempotent`: the transaction boundary of every write |
| `app/infrastructure/` | Engine (`NullPool`), DB probe (`probe.py`), ORM tables, mappers, SQLAlchemy repositories, unit of work |
| `app/interfaces/http/` | FastAPI app factory, routers, SVG renderer (`svg.py`), Pydantic schemas, error → status map, dependencies |
| `app/settings.py` | Settings from environment variables, injected into `create_app(settings)` |
| `app/main.py` | The only module that reads the environment: `app = create_app(get_settings())` |
| `alembic/` | Migrations |
| `tests/unit/` | Domain and use cases with in-memory fakes, no database |
| `tests/integration/` | HTTP and SQL against a real Postgres, including concurrency |

## Settings

| Variable | Default | Notes |
|---|---|---|
| `DATABASE_URL` | local Docker Postgres | `postgres://` URLs are converted to the psycopg driver |
| `API_PREFIX` | `/ledgerly/api` | Same path locally and in production |
| `CORS_ORIGINS` | `[]` | JSON list; only for a front end on another origin |
| `ENVIRONMENT` | `local` | |
| `SVG_PROBE_TIMEOUT_SECONDS` | `1.5` | Short timeout for live SVG DB probe fallback |

---

<p align="center">
  <a href="../../README.md">← Previous: Root README</a> ·
  <a href="../web/README.md">Next: Web README →</a> ·
  <a href="#top">↑ Back to top</a>
</p>
