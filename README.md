<p align="center">
  <a href="https://lab.esdras.tech/ledgerly/">
    <img src="docs/assets/banner.en.png" alt="Ledgerly: every cent accounted for, even under pressure. A digital wallet built with Nuxt, FastAPI and PostgreSQL." width="100%">
  </a>
</p>

<p align="center">
  <strong>English</strong> · <a href="README.pt-BR.md">Português (Brasil)</a>
</p>

<p align="center">
  <a href="https://lab.esdras.tech/ledgerly/"><img alt="Live demo" src="https://img.shields.io/badge/live-lab.esdras.tech%2Fledgerly-8b5cf6?style=flat-square"></a>
  <a href="https://lab.esdras.tech/ledgerly/api/docs"><img alt="API docs" src="https://img.shields.io/badge/API-Swagger%20UI-38bdf8?style=flat-square"></a>
  <img alt="Nuxt 4" src="https://img.shields.io/badge/Nuxt-4-00DC82?style=flat-square&logo=nuxt&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-Python%203.12-009688?style=flat-square&logo=fastapi&logoColor=white">
  <img alt="PostgreSQL" src="https://img.shields.io/badge/PostgreSQL-17-4169E1?style=flat-square&logo=postgresql&logoColor=white">
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-lightgrey?style=flat-square"></a>
</p>

# Ledgerly

A small digital wallet: open accounts, deposit, withdraw, transfer and read a statement.
The domain is simple on purpose, so the focus can be on what keeps money-handling code correct:
**integer cents**, **database transactions with row locking** and **idempotent writes**.

> [!NOTE]
> Portfolio project with demo money only. There is no sign-in yet: an account's link is its key.

## ✨ What you can try

| | |
|---|---|
| 🏦 **Accounts** | Open accounts, or create two demo accounts with some history in one click. |
| 💸 **Money movements** | Deposit, withdraw and transfer, with validation, loading and error states. |
| 📒 **Statement** | Grouped by day, with the balance after each movement, paged by cursor. |
| 🔁 **Replay** | Send the last operation again with the same `Idempotency-Key`: the API returns its first answer and the balance doesn't move. |
| 🏁 **Race** | Fire two withdrawals of the whole balance at the same moment: row locking lets exactly one through, the other gets `409 insufficient_funds`. |
| 🔎 **Under the hood** | Every request the page makes, with method, path, status, time and key. |
| 🌐 **Two languages** | English and Brazilian Portuguese, picked from the browser and switchable in the header. |

## 🧱 How it fits together

```mermaid
flowchart LR
  B[Browser] -->|/ledgerly/*| L[lab.esdras.tech<br/>Next.js proxy]
  L -->|/ledgerly/api/*| A[FastAPI<br/>Vercel Function · gru1]
  L -->|/ledgerly/*| W[Nuxt 4<br/>Vercel · gru1]
  A -->|SQLAlchemy + psycopg| D[(PostgreSQL<br/>Neon · São Paulo)]
```

The browser only calls `/ledgerly/api` on the page's own origin, so there is no CORS. The lab
forwards it in production, Nuxt's dev proxy does it locally, and the front end can also forward it
itself on its own domain. More in [Architecture](docs/ARCHITECTURE.md).

## 🛠️ Stack

| Layer | Tech |
|---|---|
| Front end | Nuxt 4, Vue 3, TypeScript, Vitest, ESLint |
| API | Python 3.12, FastAPI, Pydantic, SQLAlchemy 2.0, Alembic, pytest, Ruff |
| Database | PostgreSQL (Neon in production, Docker locally) |
| Contract | OpenAPI schema exported by the API → TypeScript types generated for the front end |
| CI | GitHub Actions, one workflow per app, triggered by path |
| Hosting | Vercel (front end + API as a Python Function), served under `lab.esdras.tech` |

## 📁 Repository layout

```text
ledgerly/
├─ apps/
│  ├─ api/                FastAPI app (routers → services → repositories), Alembic, tests
│  └─ web/                Nuxt app, served under /ledgerly/, English and Portuguese
├─ docs/                  architecture, decisions, roadmap, deploy guide, images
├─ docker-compose.yml     local Postgres (+ optional API container)
├─ Makefile               common tasks: `make help`
└─ .github/workflows/     CI for each app
```

## 🚀 Running locally

Requirements: [uv](https://docs.astral.sh/uv/), Node.js 22+, pnpm and Docker (for Postgres).

```bash
make install        # API and web dependencies
cp apps/api/.env.example apps/api/.env
make db             # Postgres on :5432
make migrate        # apply migrations
make dev-api        # API on http://localhost:8000/ledgerly/api/docs
make dev-web        # front end on http://localhost:3000/ledgerly/
```

Run everything CI runs with `make check`. The API tests need Postgres and empty the tables after
each test; set `TEST_DATABASE_URL` to keep a separate test database. They refuse to run against a
database that isn't on `localhost`. After changing an API route or schema, run `make openapi` to
refresh the front end's generated types.

## 📚 Documentation

| Document | What's inside |
|---|---|
| [Architecture](docs/ARCHITECTURE.md) | How the pieces fit, request flow, project structure |
| [Decisions](docs/DECISIONS.md) | Why integer cents, row locking, idempotency keys, one origin, two languages |
| [Roadmap](docs/ROADMAP.md) | What is done and what comes next |
| [Deploy](docs/DEPLOY.md) | Vercel, Neon and the `lab.esdras.tech` proxy |
| [API](apps/api/README.md) · [Web](apps/web/README.md) | Commands and details for each app |

## 📄 License

[MIT](LICENSE) · Made by [Guilherme Esdras](https://dev.esdras.tech)
