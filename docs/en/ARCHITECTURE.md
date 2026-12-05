# Architecture

## Overview

```text
                     lab.esdras.tech (lab proxy, Vercel)
                     │
   /ledgerly/*  ───────┼──────────────▶  web  (Nuxt, Vercel)
                     │
   /ledgerly/api/* ────┴──────────────▶  api  (FastAPI, Vercel Python Function)
                                         │
                                         ▼
                                     PostgreSQL (Neon, pooled connection)
```

- The browser only ever talks to `lab.esdras.tech`. Front end and API share one origin, so
  there is no CORS configuration in production.
- The API serves its routes under `/ledgerly/api` everywhere (locally, through the proxy and in
  production), so URLs never need rewriting and Swagger UI always finds its schema.
- Wallet data is fetched in the browser only. Server rendering delivers the page shell, so the
  web project needs no API address of its own.

## API structure

```text
apps/api/app/
├─ main.py            builds the FastAPI app and mounts it under API_PREFIX
├─ core/config.py     settings from environment variables (pydantic-settings)
├─ db/                engine, session-per-request dependency, ORM base
├─ models/            SQLAlchemy models (tables)
├─ schemas/           Pydantic models (request/response bodies)
├─ repositories/      database access only: queries, inserts, locks
├─ services/          business rules: balance checks, transfers, idempotency
└─ routers/           HTTP layer: parse input, call a service, return a schema
```

The layering mirrors a classic Spring application (Controller → Service → Repository, with
DTOs), translated to FastAPI: routers are thin, services own the rules and the transaction
boundary, repositories own SQL.

## Front end structure

```text
apps/web/app/
├─ pages/             routes (served under /ledgerly/)
├─ components/        balance card, action forms, statement, "under the hood" panel
├─ composables/       useLedgerlyApi() (typed client + request log), useI18n(), saved accounts, toasts
├─ locales/           en.ts and pt-BR.ts message catalogs (same keys, checked by TypeScript)
├─ utils/             money parsing/formatting, i18n lookup, statement grouping, chart path (unit tested)
└─ types/api.ts       generated from apps/api/openapi.json, never edited by hand
```

## A withdrawal, step by step

1. The form turns "42.50" into `4250` cents and sends
   `POST /ledgerly/api/accounts/{id}/withdrawals` with a new `Idempotency-Key`.
2. The router reads the body (Pydantic rejects floats and amounts out of range) and hands the
   work to `run_idempotent`.
3. If the key is already stored, the stored response is returned and nothing else runs.
4. Otherwise the service locks the account row (`SELECT ... FOR UPDATE`), checks the balance,
   writes the transaction row with `balance_after_cents`, and updates the balance.
5. The key and the response are inserted in the same database transaction, then it commits.
   A refusal (`409 insufficient_funds`) rolls everything back and stores nothing.
6. The front end shows the new balance and adds the row to the statement; the request appears
   in the "Under the hood" log.

## API contract

1. The API exports its OpenAPI schema to `apps/api/openapi.json` (`make openapi`).
2. The front end generates `app/types/api.ts` from that file with `openapi-typescript`.
3. CI fails if either generated file is out of date, so a breaking API change shows up as a
   type error in the front end, in the same pull request.

## Database connections on serverless

Vercel Functions can be paused or recycled between requests, so the API does not keep a
connection pool of its own (`NullPool`). It connects through Neon's pooled endpoint
(PgBouncer), which does the pooling on the database side. Automatic prepared statements are
turned off in psycopg because they don't mix with PgBouncer's transaction mode.
