# Mini Wallet

A small digital wallet: accounts, deposits, withdrawals, transfers and a transaction history.
The domain is simple on purpose, so the focus can be on what makes money-handling code correct:
integer cents, database transactions with row locking, and idempotent writes.

> **Status:** work in progress. The project skeleton, tooling, CI and health checks are in place;
> the wallet features are being built (see [docs/ROADMAP.md](docs/ROADMAP.md)).

**Live:** https://lab.esdras.tech/wallet (front end) · https://lab.esdras.tech/wallet/api/docs (API docs)

## Stack

| Layer | Tech |
|---|---|
| Front end | Nuxt 4, Vue 3, TypeScript, Vitest, ESLint |
| API | Python 3.12, FastAPI, Pydantic, SQLAlchemy 2.0, Alembic, pytest, Ruff |
| Database | PostgreSQL (Neon in production, Docker locally) |
| Contract | OpenAPI schema exported by the API → TypeScript types generated for the front end |
| CI | GitHub Actions, one workflow per app, triggered by path |
| Hosting | Vercel (front end + API as a Python Function), served under `lab.esdras.tech` |

## Repository layout

```text
mini-wallet/
├─ apps/
│  ├─ api/                FastAPI app (routers → services → repositories), Alembic, tests
│  └─ web/                Nuxt app, served under /wallet/
├─ docs/                  architecture, decisions, roadmap, deploy guide
├─ docker-compose.yml     local Postgres (+ optional API container)
├─ Makefile               common tasks: `make help`
└─ .github/workflows/     CI for each app
```

## Running locally

Requirements: [uv](https://docs.astral.sh/uv/), Node.js 22+, pnpm, and Docker (for Postgres).

```bash
make install        # API and web dependencies
cp apps/api/.env.example apps/api/.env
cp apps/web/.env.example apps/web/.env
make db             # Postgres on :5432
make migrate        # apply migrations
make dev-api        # API on http://localhost:8000/wallet/api/docs
make dev-web        # front end on http://localhost:3000/wallet/
```

The front end calls the API on the same origin (`/wallet/api`). Locally, Nuxt's dev proxy forwards
those calls to the FastAPI server; in production, the lab proxy does. No CORS setup is needed.

Run everything CI runs with `make check`. After changing an API route or schema, run
`make openapi` to refresh the front end's generated types.

## Documentation

- [Architecture](docs/ARCHITECTURE.md): how the pieces fit, request flow, project structure
- [Decisions](docs/DECISIONS.md): why integer cents, row locking, idempotency keys, and more
- [Roadmap](docs/ROADMAP.md): what is done and what comes next
- [Deploy](docs/DEPLOY.md): Vercel, Neon and the `lab.esdras.tech` proxy

## License

[MIT](LICENSE)
