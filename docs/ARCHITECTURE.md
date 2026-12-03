# Architecture

## Overview

```text
                     lab.esdras.tech (lab proxy, Vercel)
                     │
   /wallet/*  ───────┼──────────────▶  web  (Nuxt, Vercel)
                     │                   │ SSR calls go straight to the API
   /wallet/api/* ────┴──────────────▶  api  (FastAPI, Vercel Python Function)
                                         │
                                         ▼
                                     PostgreSQL (Neon, pooled connection)
```

- The browser only ever talks to `lab.esdras.tech`. Front end and API share one origin, so
  there is no CORS configuration in production.
- The API serves its routes under `/wallet/api` everywhere (locally, through the proxy and in
  production), so URLs never need rewriting and Swagger UI always finds its schema.
- During server-side rendering, Nuxt calls the API deployment directly
  (`NUXT_API_BASE_SERVER`), skipping the proxy hop.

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
├─ pages/             routes (served under /wallet/)
├─ composables/       useApiBase(): server vs browser API base URL
├─ utils/             formatCents() and other pure helpers (unit tested)
└─ types/api.ts       generated from apps/api/openapi.json, never edited by hand
```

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
