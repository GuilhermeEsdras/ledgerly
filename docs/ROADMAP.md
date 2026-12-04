# Roadmap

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

- [x] Row locking with `SELECT ... FOR UPDATE` (see [Decisions #2](DECISIONS.md))
- [x] Transfers lock both accounts in a fixed order
- [x] `Idempotency-Key` on write endpoints (see [Decisions #3](DECISIONS.md))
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

## Later

- [ ] Sign-up/sign-in with JWT, one demo account per visitor
- [ ] Rate limiting on write endpoints
- [ ] Clean up stored idempotency keys after 24 hours
- [ ] Component tests and end-to-end tests with Playwright
