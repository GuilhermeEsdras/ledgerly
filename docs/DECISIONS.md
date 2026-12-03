# Decisions

Short records of the main technical choices: the context, the decision and its trade-offs.
Status "planned" means the decision is made and the implementation is on the roadmap.

## 1. Money is stored as integer cents

**Status:** planned

- **Context:** floating-point numbers can't represent most decimal amounts exactly
  (`0.1 + 0.2 != 0.3`), and rounding errors add up over many operations.
- **Decision:** every amount is an integer number of cents (`balance_cents`, `amount_cents`),
  in the database, in the API and in the front end. Formatting to "$123.45" happens only at
  display time (`formatCents`).
- **Trade-off:** one currency per account, with a fixed number of decimal places. Fine for this
  scope; multi-currency would need a currency column and per-currency precision.

## 2. Balance updates use row locking inside a transaction

**Status:** planned

- **Context:** two withdrawals hitting the same account at the same time can both read
  "balance = 100" and both succeed, leaving the balance negative.
- **Decision:** withdrawals and transfers run in one database transaction that first locks the
  account row (`SELECT ... FOR UPDATE`), then checks the balance, writes the transaction record
  and updates the balance. A `CHECK (balance_cents >= 0)` constraint is the last line of defense.
- **Transfers:** both accounts are locked in a fixed order (lowest id first), so two opposite
  transfers can't deadlock waiting on each other.
- **Trade-off:** concurrent writes to the same account are serialized. That is the point; writes
  to different accounts still run in parallel.

## 3. Writes are idempotent (`Idempotency-Key` header)

**Status:** planned

- **Context:** clients retry. A timeout after the server processed a deposit, followed by a
  retry, must not deposit twice.
- **Decision:** write endpoints accept an `Idempotency-Key` header. The key is stored with the
  transaction under a unique constraint. If the same key arrives again, the API returns the
  original result instead of repeating the operation.
- **Trade-off:** clients must generate a key per logical operation (a UUID is enough).

## 4. One origin for front end and API

**Status:** done

- **Context:** the front end and the API are separate Vercel projects.
- **Decision:** a small "lab" project proxies `lab.esdras.tech/wallet/*` to the front end and
  `/wallet/api/*` to the API. The API serves its routes under `/wallet/api` itself, so the path
  is the same locally, through the proxy and in production.
- **Trade-off:** one extra hop for browser requests. In exchange: no CORS, one domain for many
  projects, and each project still deploys independently.

## 5. Serverless-friendly database access

**Status:** done

- **Context:** serverless instances come and go; holding a connection pool per instance can
  exhaust database connections.
- **Decision:** `NullPool` in SQLAlchemy and Neon's pooled (PgBouncer) connection string.
- **Trade-off:** a connection is opened per request. Acceptable at this scale; a long-running
  server would use a regular pool instead.

## 6. Monorepo without a monorepo tool

**Status:** done

- **Context:** two apps, one in Python and one in TypeScript.
- **Decision:** one repository (`apps/api`, `apps/web`), a `Makefile` for common tasks, and one
  CI workflow per app filtered by path. No Turborepo or workspaces.
- **Trade-off:** no shared task cache. With two apps and fast pipelines, a monorepo tool would
  add more configuration than it saves.
