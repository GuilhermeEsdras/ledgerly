<a id="top"></a>

# Roadmap

[← Deploy](DEPLOY.md) · [README](../README.md) · [API README](../apps/api/README.md) · [Web README](../apps/web/README.md)

## Done

- [x] Monorepo layout (`apps/api`, `apps/web`), Makefile, docker-compose
- [x] FastAPI app with settings, database session, layered folders, health checks
- [x] Alembic wired to the app settings and models
- [x] Nuxt app served under `/ledgerly/`, same-origin API calls, dev proxy
- [x] OpenAPI export → generated TypeScript types
- [x] CI: Ruff, pytest and schema check (API); ESLint, typecheck, Vitest, types check and build (web)

### Core API

- [x] Models: `Account` (`balance_cents`, `CHECK >= 0`), `Transaction`
      (type, `amount_cents > 0`, `balance_after_cents`) and `IdempotencyKey`
- [x] First migration, applied by the tests themselves
- [x] `POST /accounts`, `GET /accounts/{id}`
- [x] `POST /accounts/{id}/deposits`
- [x] `POST /accounts/{id}/withdrawals` (409 on insufficient funds)
- [x] `POST /transfers` (one `transfer_out` and one `transfer_in` row, same `transfer_id`)
- [x] `GET /accounts/{id}/transactions` (cursor pagination, newest first)
- [x] Tests for each endpoint, against a real Postgres

### Correctness

- [x] Row locking with `SELECT ... FOR UPDATE` (see [Decisions #2](en/DECISIONS.md))
- [x] Transfers lock both accounts in a fixed order
- [x] `Idempotency-Key` on write endpoints (see [Decisions #3](en/DECISIONS.md))
- [x] Concurrency tests: simultaneous withdrawals, opposite transfers, simultaneous retries

### Front end

- [x] Home: API status, saved accounts, new account, two demo accounts in one click
- [x] Account page: animated balance, balance chart, statement grouped by day, "load more"
- [x] Deposit, withdrawal and transfer forms with loading, error and success states
- [x] "Under the hood": request log, replay with the same key, race two withdrawals
- [x] Mobile layout, keyboard focus, reduced motion
- [x] English and Brazilian Portuguese, chosen from the browser and switchable in the header
- [x] Ledgerly mark, favicons and social preview image
- [x] Unit tests for money parsing, statement grouping, the chart and the translations

### Deploy

- [x] Neon database and Vercel projects in São Paulo (see [DEPLOY.md](DEPLOY.md))
- [x] Live at `lab.esdras.tech/ledgerly` (the old `/wallet` address redirects)
- [x] The front end also works on its own Vercel address (`LEDGERLY_API_ORIGIN`)

### 0.2: Clean Architecture, contract and polish

- [x] API in four rings: pure domain (`Money`, `Account`, `Transaction`), use cases with ports,
      SQLAlchemy infrastructure, thin HTTP layer ([Decisions #9](en/DECISIONS.md))
- [x] Unit tests for the domain and use cases with in-memory fakes, no database
- [x] One error shape for every status, validation included; error codes as an OpenAPI enum
- [x] `GET /accounts?ids=` reads up to 50 accounts in one request (no N+1 on the home page)
- [x] Limits and error codes generated for the front end from the OpenAPI schema
- [x] Exact versions pinned in Python and JavaScript
- [x] Web organized per feature (`features/accounts`, `features/demo`, `features/docs`)
- [x] Bank cards with 3D tilt, a technology marquee, a WebGL black hole background, page
      transitions and skeletons, all off with reduced motion
- [x] Spanish, the third language
- [x] `/ledgerly/docs`: the engineering docs inside the app, in three languages
- [x] Architecture, decisions and engineering principles in `docs/en`, `docs/pt-BR`, `docs/es`

### 0.3: guard rails for the public demo

- [x] Firewall rate limit per IP, global write cap per hour (`429 write_limit_reached`)
- [x] Daily purge of demo data older than 48 hours, idempotency keys included (DECISIONS #13)

### 0.4: double-entry ledger

- [x] Journal entries and postings for every write, balanced at commit by the database
- [x] Reconciliation of stored balances against the journal (DECISIONS #14)

### 0.5: CI hardening, dynamic SVG & multilingual docs

- [x] Unified `ci-ok` gate with path filtering, SHA-pinned Actions, Dependabot v2, and `SECURITY.md`
- [x] Animated pure-SVG cover & live status badges (`GET /svg/cover`, `GET /svg/badge/status`,
      `GET /svg/badge/invariants`) with `en`, `pt-BR`, `es` and dark/light themes
- [x] Interlinked multilingual READMEs with `<picture>` dark/light theme adaptation

## Later

- [ ] Sign-up/sign-in with JWT, one demo account per visitor
- [ ] Per-user write limits, once there is sign-in (today: per IP at the firewall, global cap)
- [ ] Component tests and end-to-end tests with Playwright
- [ ] Transactional outbox and a queue for notifications (see
      [Engineering principles](en/ENGINEERING-PRINCIPLES.md#from-a-demo-to-millions))

---

<p align="center">
  <a href="DEPLOY.md">← Previous: Deploy</a> ·
  <a href="../README.md">Back to README</a> ·
  <a href="#top">↑ Back to top</a>
</p>
