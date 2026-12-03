# Roadmap

## Done

- [x] Monorepo layout (`apps/api`, `apps/web`), Makefile, docker-compose
- [x] FastAPI app with settings, database session, layered folders, health checks
- [x] Alembic wired to the app settings and models
- [x] Nuxt app served under `/wallet/`, same-origin API calls, dev proxy
- [x] OpenAPI export → generated TypeScript types
- [x] CI: Ruff, pytest and schema check (API); ESLint, typecheck, Vitest, types check and build (web)

## Next: core API

- [ ] Models: `Account` (`balance_cents`, `CHECK >= 0`) and `Transaction`
      (type, `amount_cents > 0`, `idempotency_key`)
- [ ] First migration: `make migration m="create accounts and transactions"`
- [ ] `POST /accounts`, `GET /accounts/{id}`
- [ ] `POST /accounts/{id}/deposits`
- [ ] `POST /accounts/{id}/withdrawals` (409 on insufficient funds)
- [ ] `POST /transfers`
- [ ] `GET /accounts/{id}/transactions` (paginated)
- [ ] Tests for each endpoint, against a real Postgres (local Docker / CI service)

## Next: correctness

- [ ] Row locking with `SELECT ... FOR UPDATE` (see [Decisions #2](DECISIONS.md))
- [ ] Transfers lock both accounts in a fixed order
- [ ] `Idempotency-Key` on write endpoints (see [Decisions #3](DECISIONS.md))
- [ ] Concurrency test: two simultaneous withdrawals, only one succeeds

## Next: front end

- [ ] Account page: balance and transaction history
- [ ] Deposit, withdrawal and transfer forms with loading and error states
- [ ] Component tests

## Next: deploy

- [ ] Neon database and Vercel projects (see [DEPLOY.md](DEPLOY.md))
- [ ] Live at `lab.esdras.tech/wallet`

## Later

- [ ] Sign-up/sign-in with JWT, one demo account per visitor
- [ ] Rate limiting on write endpoints
- [ ] End-to-end tests with Playwright
