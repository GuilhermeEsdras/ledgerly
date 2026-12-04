# Mini Wallet

A small digital wallet: accounts, deposits, withdrawals, transfers and a transaction history.
The domain is simple on purpose, so the focus can be on what makes money-handling code correct:
integer cents, database transactions with row locking, and idempotent writes.

## What it does

- Open accounts, then deposit, withdraw and transfer between them.
- Read a statement grouped by day, with the balance after each movement, paged by cursor.
- Watch the safety rules work from the account page ("Under the hood"):
  - **Send the last operation again** repeats a request with the same `Idempotency-Key`;
    the API replays its first answer and the balance doesn't move.
  - **Race two withdrawals** fires two requests for the whole balance at the same moment;
    row locking lets exactly one win, and the other gets `409 insufficient_funds`.
- Every request the page makes is listed with its method, path, status and time.

There is no sign-in yet: an account's id works as its access link, so it holds demo money only.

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
make db             # Postgres on :5432
make migrate        # apply migrations
make dev-api        # API on http://localhost:8000/wallet/api/docs
make dev-web        # front end on http://localhost:3000/wallet/
```

The front end calls the API on the same origin (`/wallet/api`). Locally, Nuxt's dev proxy forwards
those calls to the FastAPI server; in production, the lab proxy does. No CORS setup is needed.

Run everything CI runs with `make check`. The API tests need Postgres and empty the tables
after each test; set `TEST_DATABASE_URL` to keep a separate test database. They refuse to run
against a database that isn't on `localhost`. After changing an API route or schema, run
`make openapi` to refresh the front end's generated types.

## Documentation

- [Architecture](docs/ARCHITECTURE.md): how the pieces fit, request flow, project structure
- [Decisions](docs/DECISIONS.md): why integer cents, row locking, idempotency keys, and more
- [Roadmap](docs/ROADMAP.md): what is done and what comes next
- [Deploy](docs/DEPLOY.md): Vercel, Neon and the `lab.esdras.tech` proxy

## License

[MIT](LICENSE)
