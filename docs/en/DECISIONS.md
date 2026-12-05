# Decisions

Short records of the main technical choices: the context, the decision and its trade-offs.

## 1. Money is stored as integer cents

**Status:** done

- **Context:** floating-point numbers can't represent most decimal amounts exactly
  (`0.1 + 0.2 != 0.3`), and rounding errors add up over many operations.
- **Decision:** every amount is an integer number of cents (`balance_cents`, `amount_cents`),
  in the database, in the API and in the front end. Formatting to "$123.45" happens only at
  display time (`formatCents`). The front end parses what the user types ("12,50" or "$1,234.56")
  into cents with string math, never with `parseFloat`. Amounts are capped at $1,000,000.00 per
  operation.
- **Trade-off:** one currency per account, with a fixed number of decimal places. Fine for this
  scope; multi-currency would need a currency column and per-currency precision.

## 2. Balance updates use row locking inside a transaction

**Status:** done

- **Context:** two withdrawals hitting the same account at the same time can both read
  "balance = 100" and both succeed, leaving the balance negative.
- **Decision:** withdrawals and transfers run in one database transaction that first locks the
  account row (`SELECT ... FOR UPDATE`), then checks the balance, writes the transaction record
  and updates the balance. A `CHECK (balance_cents >= 0)` constraint is the last line of defense.
- **Transfers:** both accounts are locked in a fixed order (sorted by id), so two opposite
  transfers can't deadlock waiting on each other.
- **Proof:** `tests/test_concurrency.py` sends simultaneous requests from separate threads.
  Without the lock, two withdrawals of the whole balance both succeed.
- **Trade-off:** concurrent writes to the same account are serialized. That is the point; writes
  to different accounts still run in parallel.

## 3. Writes are idempotent (`Idempotency-Key` header)

**Status:** done

- **Context:** clients retry. A timeout after the server processed a deposit, followed by a
  retry, must not deposit twice.
- **Decision:** write endpoints accept an `Idempotency-Key` header. The key is saved in its own
  table (primary key), with the endpoint, a hash of the request body and the response, in the
  same database transaction as the operation. If the key arrives again, the API returns the
  stored response with the header `Idempotent-Replayed: true`.
- **Details:**
  - Same key with a different body or endpoint: `422 idempotency_key_reused`.
  - Two requests with the same key at the same time: the second insert hits the primary key,
    rolls back its whole operation and replays the first one's response.
  - Errors are not stored. A withdrawal refused for lack of funds can be retried with the same
    key after a deposit. The front end keeps the key until the operation succeeds or the user
    changes the form.
- **Trade-off:** clients must generate a key per logical operation (a UUID is enough), and the
  table grows; keys can be deleted after a day (on the roadmap).

## 4. One origin for front end and API

**Status:** done

- **Context:** the front end and the API are separate Vercel projects.
- **Decision:** a small "lab" project proxies `lab.esdras.tech/ledgerly/*` to the front end and
  `/ledgerly/api/*` to the API. The API serves its routes under `/ledgerly/api` itself, so the path
  is the same locally, through the proxy and in production.
- **Trade-off:** one extra hop for browser requests. In exchange: no CORS, one domain for many
  projects, and each project still deploys independently.
- **Also:** the front end can forward `/ledgerly/api/*` itself (a Nitro route rule, turned on by
  `LEDGERLY_API_ORIGIN` at build time), so its own Vercel address works without the lab.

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

## 7. The account id is the access link, for now

**Status:** done (until sign-in exists)

- **Context:** a public demo needs to be usable without creating a login first.
- **Decision:** account ids are random UUIDs and there is no authentication. Knowing an id is
  enough to use the account, like an unlisted link. The browser remembers the accounts it
  opened (`localStorage`).
- **Trade-off:** fine for demo money, not for real money. Sign-in with one account per visitor
  is on the roadmap; the services already take the account id as input, so auth becomes a
  check in the routers.

## 8. Two languages without an i18n library

**Status:** done

- **Context:** the interface needs English and Brazilian Portuguese, rendered on the server
  without a flash of the wrong language.
- **Decision:** two typed message catalogs (`app/locales/en.ts`, `pt-BR.ts`) and a small
  `useI18n()` composable. The language comes from a cookie or, on the first visit, from the
  `Accept-Language` header, which the server can read too. Amounts stay in US dollars and are
  only written the way each language writes numbers (`$1,284.50` / `US$ 1.284,50`).
- **Trade-off:** no pluralization rules or lazy loading. In exchange: no dependency, and
  TypeScript fails the build when the Portuguese catalog misses a key or a `t()` call names one
  that doesn't exist. A unit test also checks that both catalogs use the same placeholders.
