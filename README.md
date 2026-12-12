<a id="top"></a>

<p align="center">
  <a href="https://lab.esdras.tech/ledgerly/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://lab.esdras.tech/ledgerly/api/svg/cover?theme=dark&amp;lang=en">
      <source media="(prefers-color-scheme: light)" srcset="https://lab.esdras.tech/ledgerly/api/svg/cover?theme=light&amp;lang=en">
      <img src="https://lab.esdras.tech/ledgerly/api/svg/cover?theme=dark&amp;lang=en" alt="Ledgerly: every cent accounted for, even under pressure. A double-entry digital wallet built with Nuxt, FastAPI and PostgreSQL." width="100%">
    </picture>
  </a>
</p>

<p align="center">
  <strong>English</strong> · <a href="README.pt-BR.md">Português (Brasil)</a> · <a href="README.es.md">Español</a>
</p>

<!-- Static tech & tooling badges -->
<p align="center">
  <img alt="Nuxt 4" src="https://img.shields.io/badge/Nuxt-4-00DC82?style=flat-square&logo=nuxt&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-Python%203.12-009688?style=flat-square&logo=fastapi&logoColor=white">
  <img alt="PostgreSQL 17" src="https://img.shields.io/badge/PostgreSQL-17-4169E1?style=flat-square&logo=postgresql&logoColor=white">
  <img alt="SQLAlchemy 2.0" src="https://img.shields.io/badge/SQLAlchemy-2.0-D71F00?style=flat-square&logo=sqlalchemy&logoColor=white">
  <img alt="TypeScript" src="https://img.shields.io/badge/TypeScript-strict-3178C6?style=flat-square&logo=typescript&logoColor=white">
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-lightgrey?style=flat-square"></a>
</p>

<!-- Interactive & live status badges -->
<p align="center">
  <a href="https://lab.esdras.tech/ledgerly/"><img alt="Live demo" src="https://img.shields.io/badge/live-lab.esdras.tech%2Fledgerly-8b5cf6?style=flat-square"></a>
  <a href="https://lab.esdras.tech/ledgerly/docs"><img alt="Engineering docs" src="https://img.shields.io/badge/docs-engineering-a78bfa?style=flat-square"></a>
  <a href="https://lab.esdras.tech/ledgerly/api/docs"><img alt="API Swagger UI" src="https://img.shields.io/badge/API-Swagger%20UI-38bdf8?style=flat-square"></a>
  <a href="https://github.com/GuilhermeEsdras/ledgerly/actions/workflows/ci.yml"><img alt="CI status" src="https://github.com/GuilhermeEsdras/ledgerly/actions/workflows/ci.yml/badge.svg?branch=main"></a>
  <a href="https://lab.esdras.tech/ledgerly/api/health/db">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://lab.esdras.tech/ledgerly/api/svg/badge/status?theme=dark&amp;lang=en">
      <source media="(prefers-color-scheme: light)" srcset="https://lab.esdras.tech/ledgerly/api/svg/badge/status?theme=light&amp;lang=en">
      <img alt="Live API + PostgreSQL status" src="https://lab.esdras.tech/ledgerly/api/svg/badge/status?theme=dark&amp;lang=en">
    </picture>
  </a>
  <a href="docs/en/DECISIONS.md">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://lab.esdras.tech/ledgerly/api/svg/badge/invariants?theme=dark&amp;lang=en">
      <source media="(prefers-color-scheme: light)" srcset="https://lab.esdras.tech/ledgerly/api/svg/badge/invariants?theme=light&amp;lang=en">
      <img alt="Ledger invariants" src="https://lab.esdras.tech/ledgerly/api/svg/badge/invariants?theme=dark&amp;lang=en">
    </picture>
  </a>
  <a href="SECURITY.md"><img alt="Security policy" src="https://img.shields.io/badge/security-private%20reporting-059669?style=flat-square"></a>
</p>

# Ledgerly

An open-source **ledger API** for the balances in your product: prepaid credits, wallets, seller payouts, reward points. Ledgerly records who has how much, and why; the money itself stays with your bank or payment provider. What it gets right is what balance code usually gets wrong: **integer cents**, **double-entry bookkeeping**, **database row locking (`SELECT ... FOR UPDATE`)**, and **idempotent writes (`Idempotency-Key`)**, in a **4-ring Clean Architecture** API whose rules execute without a web framework or database.

> [!NOTE]
> Early stage. Today the API speaks accounts, deposits, withdrawals and transfers in USD; API keys, multi-currency, multi-leg entries, holds and webhooks are next (see the [Roadmap](docs/ROADMAP.md)). The live playground uses demo money only, has no sign-in yet (an account's link is its key), deletes demo accounts after 48 hours and limits writes to protect free-tier infrastructure.

## Table of Contents

- [What you can test live](#-what-you-can-test-live)
- [Why these guarantees matter](#-why-these-guarantees-matter)
- [How the pieces fit together](#-how-the-pieces-fit-together)
- [How the live SVG works](#-how-the-live-svg-works)
- [Stack & quality gates](#-stack--quality-gates)
- [Repository layout](#-repository-layout)
- [Running locally](#-running-locally)
- [Connected documentation](#-connected-documentation)
- [License & security](#-license--security)

## ✨ What you can test live

| Feature | What happens in practice |
|---|---|
| 🏦 **Accounts** | Open accounts or generate two seeded demo accounts in one click, rendered as interactive 3D-tilting cards. |
| 💸 **Money movements** | Deposit, withdraw, and transfer with domain validation, optimistic feedback, and structured error handling. |
| 📒 **Double-entry statement** | Every movement writes balanced debit/credit postings (`Σ = 0`) and returns a cursor-paginated statement grouped by day. |
| 🔁 **Idempotent replay** | Re-send the last request with the same `Idempotency-Key`: the API returns the stored response (`Idempotent-Replayed: true`) without touching balances. |
| 🏁 **Concurrency race** | Trigger two full-balance withdrawals simultaneously: `FOR UPDATE` serializes access so one succeeds and the second returns `409 insufficient_funds`. |
| 🔎 **Under the hood** | Live request inspector showing HTTP method, path, status code, latency, and idempotency key for every action. |
| 📐 **Engineering docs** | [`/ledgerly/docs`](https://lab.esdras.tech/ledgerly/docs): interactive walkthrough of the 4 rings, step-by-step transaction flow, SOLID examples, and scaling path. |
| 🌐 **Multilingual UI** | English, Brazilian Portuguese, and Spanish across UI, error messages, documentation, and dynamic SVG banners. |

## 🛡️ Why these guarantees matter

- **Integer cents (`Money`)**: Floating-point math accumulates rounding drift (`0.1 + 0.2 != 0.3`). Every amount is stored and transported as an integer number of cents.
- **Double-entry journal + deferred check**: Every write records balanced postings in `journal_entries` and `postings` verified by a PostgreSQL deferred constraint trigger at commit.
- **Deadlock-free row locks**: Withdrawals and transfers lock target rows with `SELECT ... FOR UPDATE`, always ordering account UUIDs deterministically during transfers.
- **Single-origin proxy**: The browser calls `/ledgerly/api/*` on `lab.esdras.tech` directly, avoiding CORS complexity and preflight latency.
- **OpenAPI as SSOT**: Python schemas export `openapi.json`, from which the Nuxt client generates strict TypeScript types and shared validation limits (`pnpm gen:api`).

## 🧱 How the pieces fit together

```mermaid
flowchart LR
  B[Browser] -->|/ledgerly/*| L[lab.esdras.tech<br/>Next.js proxy]
  L -->|/ledgerly/api/*| A[FastAPI<br/>Vercel Function · gru1]
  L -->|/ledgerly/*| W[Nuxt 4<br/>Vercel · gru1]
  A -->|SQLAlchemy + psycopg| D[(PostgreSQL 17<br/>Neon · São Paulo)]
```

Inside `apps/api`, dependencies point strictly inward across four rings (`domain -> application <- infrastructure / interfaces/http`):

```mermaid
flowchart LR
  H[interfaces/http<br/>FastAPI · SVG · OpenAPI] --> AP[application<br/>use cases · ports]
  I[infrastructure<br/>SQLAlchemy · probes] --> AP
  AP --> D[domain<br/>Money · Account · JournalEntry]
```

Deep dive in [Architecture](docs/en/ARCHITECTURE.md) and [Decisions](docs/en/DECISIONS.md).

## 🎨 How the live SVG works

The animated cover banner and status badges at the top of this README are generated on demand by FastAPI with **zero JavaScript**:

1. **Isolated HTTP layer**: Dedicated endpoints (`/svg/cover`, `/svg/badge/status`, `/svg/badge/invariants`) live strictly in `interfaces/http` and are marked `include_in_schema=False`, keeping `openapi.json` and frontend generated types clean.
2. **Fast real-time probe**: A lightweight infrastructure probe checks API readiness and runs `SELECT 1` on PostgreSQL with a short timeout (`1.5s`), falling back gracefully (`warming` / `degraded`) on cold starts or outages.
3. **Pure SVG + CSS `@keyframes`**: Animations use CSS `@keyframes` and respect `prefers-reduced-motion`, containing zero `<script>` tags so GitHub's `camo` image proxy serves them safely.
4. **Short-lived caching & theme switching**: Responses return `Content-Type: image/svg+xml; charset=utf-8`, `X-Content-Type-Options: nosniff`, and `Cache-Control: public, max-age=30, s-maxage=30, stale-while-revalidate=60`, while Markdown `<picture>` + `prefers-color-scheme` automatically serves `dark` or `light`.

## 🛠️ Stack & quality gates

| Layer | Technologies & Gates |
|---|---|
| **Front end** | Nuxt 4, Vue 3, TypeScript, ESLint, `vue-tsc`, Vitest, Unicorn Studio (WebGL background) |
| **API** | Python 3.12, FastAPI, Pydantic, SQLAlchemy 2.0, Alembic, Ruff, pytest (unit + real Postgres integration) |
| **Database** | PostgreSQL 17 (Neon in production, Docker Compose locally) |
| **Contract** | `scripts.export_openapi` → `openapi.json` → `pnpm gen:api` (`app/types/`) |
| **CI & Security** | Unified `ci-ok` gate with path filtering, SHA-pinned Actions, minimal `permissions`, Dependabot v2, private advisories (`SECURITY.md`) |
| **Hosting** | Vercel (Web + API Function in `gru1`), served under `lab.esdras.tech/ledgerly` |

## 📁 Repository layout

```text
ledgerly/
├─ apps/
│  ├─ api/                FastAPI 4-ring Clean Architecture (apps/api/README.md)
│  └─ web/                Nuxt 4 feature-sliced frontend (apps/web/README.md)
├─ docs/
│  ├─ en/ pt-BR/ es/      Architecture, Decisions, Engineering Principles
│  ├─ DEPLOY.md           Vercel, Neon, and lab.esdras.tech proxy setup
│  └─ ROADMAP.md          Delivered milestones and next iterations
├─ .github/
│  ├─ workflows/          ci.yml (ci-ok gate) + reusable api.yml and web.yml
│  └─ dependabot.yml      Weekly grouped dependency updates
├─ docker-compose.yml     Local PostgreSQL 17 + optional API container
├─ Makefile               Developer shortcuts (`make help`)
└─ SECURITY.md            Private vulnerability reporting policy
```

## 🚀 Running locally

Requirements: [uv](https://docs.astral.sh/uv/), Node.js 24 (22+), `pnpm`, and Docker.

```bash
make install        # install API and Web dependencies
cp apps/api/.env.example apps/api/.env
make db             # start PostgreSQL 17 on :5432
make migrate        # apply Alembic migrations
make dev-api        # FastAPI on http://localhost:8000/ledgerly/api/docs
make dev-web        # Nuxt 4 on http://localhost:3000/ledgerly/
```

Run all lint, typecheck, and test checks with `make check`. When API routes or limits change, run `make openapi` to keep `openapi.json` and `apps/web/app/types/` synchronized.

## 📚 Connected documentation

| Document | Scope |
|---|---|
| [API README](apps/api/README.md) | Endpoints (including SVG routes), commands, 4-ring layout, settings |
| [Web README](apps/web/README.md) | Feature folders, i18n, generated types, typography, motion tokens |
| [Architecture](docs/en/ARCHITECTURE.md) | System diagram, withdrawal flow, error shape, serverless DB pooling |
| [Decisions](docs/en/DECISIONS.md) | ADRs covering integer cents, row locks, idempotency, double-entry ledger |
| [Engineering Principles](docs/en/ENGINEERING-PRINCIPLES.md) | SSOT, DRY, KISS, YAGNI, SOLID mapped to real files, scaling notes |
| [Deploy Guide](docs/DEPLOY.md) | Production setup on Neon, Vercel, and `lab.esdras.tech` |
| [Roadmap](docs/ROADMAP.md) | Completed milestones and planned evolutions |

## 📄 License & security

- **License:** [MIT](LICENSE) · Crafted by [Guilherme Esdras](https://developer.esdras.tech)
- **Security:** Please report vulnerabilities privately through [GitHub Security Advisories](SECURITY.md).

---

<p align="center">
  <a href="apps/api/README.md">Next: API README →</a> ·
  <a href="docs/en/ARCHITECTURE.md">Architecture</a> ·
  <a href="#top">↑ Back to top</a>
</p>
