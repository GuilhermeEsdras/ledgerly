<a id="top"></a>

# Decisions

[← Architecture](ARCHITECTURE.md) · **English** · [Português (Brasil)](../pt-BR/DECISIONS.md) · [Español](../es/DECISIONS.md) · [Engineering principles →](ENGINEERING-PRINCIPLES.md)

Short records of the main technical choices: the context, the decision and its trade-offs. Code
comments point here by number (for example `docs/en/DECISIONS.md #2`), so numbers never change.

## 1. Money is stored as integer cents

**Status:** done

- **Context:** floating-point numbers can't represent most decimal amounts exactly
  (`0.1 + 0.2 != 0.3`), and rounding errors add up over many operations.
- **Decision:** every amount is an integer number of cents, in the database, in the API and in the
  front end. The domain wraps it in `Money` (`apps/api/app/domain/money.py`), a frozen value that
  refuses floats, booleans and negatives. Formatting to "$123.45" happens only at display time;
  the front end parses what people type with string math, never `parseFloat`. One operation is
  capped at $1,000,000.00 (`MAX_OPERATION_CENTS`).
- **Trade-off:** one currency per account, with a fixed number of decimal places. Multi-currency
  would need a currency column and per-currency precision.

## 2. Balance updates use row locking inside a transaction

**Status:** done

- **Context:** two withdrawals hitting the same account at the same time can both read
  "balance = 100" and both succeed, leaving the balance negative.
- **Decision:** withdrawals and transfers run in one database transaction that first locks the
  account row (`SELECT ... FOR UPDATE`), then lets the domain check the balance, writes the
  statement row and updates the balance. A `CHECK (balance_cents >= 0)` constraint is the last
  line of defense.
- **Transfers:** both accounts are locked in a fixed order (sorted by id), so two opposite
  transfers can't deadlock waiting on each other.
- **Proof:** `apps/api/tests/integration/test_concurrency.py` sends simultaneous requests from
  separate threads. Without the lock, two withdrawals of the whole balance both succeed.
- **Trade-off:** concurrent writes to the same account are serialized. That is the point; writes
  to different accounts still run in parallel.

## 3. Writes are idempotent (`Idempotency-Key` header)

**Status:** done

- **Context:** clients retry. A timeout after the server processed a deposit, followed by a
  retry, must not deposit twice.
- **Decision:** write endpoints accept an `Idempotency-Key` header. The key is saved in its own
  table (primary key) with the endpoint, a hash of the request and the response, in the same
  transaction as the operation (`apps/api/app/application/idempotency.py`). If the key arrives
  again, the API returns the stored response with `Idempotent-Replayed: true`.
- **Details:**
  - Same key with a different body or endpoint: `422 idempotency_key_reused`.
  - Two requests with the same key at the same time: the second insert hits the primary key,
    rolls back its whole operation and replays the first one's response.
  - Errors are not stored. A withdrawal refused for lack of funds can be retried with the same
    key after a deposit. The front end keeps the key until the operation succeeds or the form
    changes.
- **Trade-off:** clients must generate a key per logical operation (a UUID is enough), and the
  table grows; deleting keys after a day is on the roadmap.

## 4. One origin for front end and API

**Status:** done

- **Context:** the front end and the API are separate Vercel projects.
- **Decision:** the lab proxies `lab.esdras.tech/ledgerly/*` to the front end and
  `/ledgerly/api/*` to the API. The API serves its routes under `/ledgerly/api` itself, so the
  path is the same locally, through the proxy and in production.
- **Trade-off:** one extra hop for browser requests. In exchange: no CORS, one domain for many
  projects, and each project still deploys on its own.
- **Also:** the front end can forward `/ledgerly/api/*` itself (a Nitro route rule, turned on by
  `LEDGERLY_API_ORIGIN` at build time), so its own Vercel address works without the lab.

## 5. Serverless-friendly database access

**Status:** done

- **Context:** serverless instances come and go; holding a pool per instance can exhaust the
  database's connections.
- **Decision:** `NullPool` in SQLAlchemy and Neon's pooled (PgBouncer) connection string, with
  automatic prepared statements turned off.
- **Trade-off:** a connection is opened per request. Acceptable at this scale; a long-running
  server would use a regular pool instead.

## 6. Monorepo without a monorepo tool

**Status:** done

- **Context:** two apps, one in Python and one in TypeScript.
- **Decision:** one repository (`apps/api`, `apps/web`), a `Makefile` for common tasks, and one CI
  workflow per app filtered by path. No Turborepo or workspaces.
- **Trade-off:** no shared task cache. With two apps and fast pipelines, a monorepo tool would add
  more configuration than it saves.

## 7. The account id is the access link, for now

**Status:** done (until sign-in exists)

- **Context:** a public demo needs to be usable without creating a login first.
- **Decision:** account ids are random UUIDs and there is no authentication. Knowing an id is
  enough to use the account, like an unlisted link. The browser remembers the accounts it opened
  (`localStorage`, key `ledgerly_accounts`).
- **Trade-off:** fine for demo money, not for real money. Sign-in is on the roadmap; use cases
  already take the account id as input, so auth becomes a check in the HTTP layer.

## 8. Three languages without an i18n library

**Status:** done (Spanish added in 0.2)

- **Context:** the interface needs English, Brazilian Portuguese and Spanish, rendered on the
  server without a flash of the wrong language.
- **Decision:** typed message catalogs (`app/locales/en.ts`, `pt-BR.ts`, `es.ts`) and a small
  `useI18n()` composable. The first visit renders in English. The server restores any language
  the visitor saved with the header switch. Amounts stay in US dollars and follow the selected
  language's number format.
- **Trade-off:** no pluralization rules or lazy loading. In exchange: no dependency, and
  TypeScript fails the build when a catalog misses a key. Error messages must cover every API
  error code (`satisfies Record<ApiErrorCode, string>`), and a unit test checks placeholders.

## 9. Clean Architecture in the API

**Status:** done (0.2)

- **Context:** version 0.1 had routers → services → repositories, with services importing
  SQLAlchemy and errors knowing their HTTP status. Testing a rule needed a database, and moving a
  rule to a CLI or a worker would drag FastAPI along.
- **Decision:** four rings (`domain`, `application`, `infrastructure`, `interfaces/http`) with
  dependencies pointing inwards only. Ports are `typing.Protocol`; a unit of work owns commit and
  rollback; HTTP statuses live in one map. Details in [Architecture](ARCHITECTURE.md).
- **How it was done:** in five commits, with the 75 tests green after each one. The database
  schema did not change (`alembic check` reports no difference), so production needed no
  migration.
- **Trade-off:** more files and a mapping step between rows and domain objects. In exchange, the
  rules run in microseconds in unit tests with fakes, and each ring can change on its own.

## 10. Limits and error codes come from the API schema

**Status:** done (0.2)

- **Context:** the front end repeated `60`, `140`, the amount cap and the list of error codes by
  hand. A change in the API would silently drift.
- **Decision:** the domain constants feed the Pydantic schemas, the schemas feed `openapi.json`,
  and `pnpm gen:api` writes both `app/types/api.ts` and `app/types/api-contract.ts`
  (`API_LIMITS`, `API_ERROR_CODES`). CI fails if the generated files are out of date.
- **Trade-off:** one more generated file. In exchange, every limit has exactly one source.

## 11. Read many accounts in one request

**Status:** done (0.2)

- **Context:** the home page fetched one balance per saved account card: N requests for N cards.
- **Decision:** `GET /accounts?ids=a&ids=b` returns the accounts it finds, in the order asked,
  at most 50 ids, duplicates ignored. Missing ids are simply left out, so the card shows "not
  found" without an error for the whole list.
- **Trade-off:** a slightly bigger endpoint surface. In exchange, one round trip, one query.

## 12. Heavy visuals are opt-in by the device

**Status:** done (0.2)

- **Context:** the page has a WebGL background, a 3D card tilt and a moving technology strip.
  They must never cost people on slow phones, data saver or reduced motion.
- **Decision:** the WebGL runtime is pinned (v1.4.29) and downloads only with motion allowed,
  Save-Data off and WebGL available; it gives up after 10 s or a lost context and the static sky
  stays. Tilt is off for coarse pointers. Animations use `transform` and `opacity` only, with the
  same curves and durations as the Esdras Tech identity.
- **Trade-off:** people with reduced motion see a calmer page. That is the point.

## 13. Guard rails for a public demo without sign-in

**Status:** done (0.3)

- **Context:** anyone can write to the live demo. The database is on Neon's free plan (100
  compute hours a month, 1 GB) and the API on Vercel Hobby (1 million function calls a month,
  shared with other sites). Abuse can't cost money, but it can take the demo, or the whole
  Vercel account, offline.
- **Decision:** three layers. A Vercel Firewall rule limits `/ledgerly/api` to 60 requests a
  minute per IP before any function runs. The API refuses new writes with `429
  write_limit_reached` after `MAX_WRITES_PER_HOUR` (default 1000) accounts and statement lines
  in the last hour, across all visitors; replays of an Idempotency-Key are still answered. A
  Vercel Cron calls `/maintenance/purge` once a day, which deletes accounts older than
  `DEMO_RETENTION_HOURS` (48), every account that moved money with one of them (so no statement
  keeps half a transfer) and old idempotency keys. The route needs `CRON_SECRET` and is not in
  the OpenAPI schema.
- **Trade-off:** the cap is global, so one abuser can pause writes for everyone for up to an
  hour; the per-IP rule makes that harder. Count and write aren't atomic, so the cap can be
  passed by a few rows. Data lives for at most 48 hours, as the home page says. Sign-in
  (roadmap) is what would replace the global cap with a per-user one.

## 14. Double-entry journal behind the balances

**Status:** done (0.4)

- **Context:** each account stored its balance and a statement line per movement. Nothing tied
  the two together, and nothing proved that money was only moved, never created or lost.
- **Decision:** every write also records a journal entry with two postings that add up to zero
  (`journal_entries`, `postings`). Money entering or leaving the system is posted against the
  outside world, a posting with no account. A deferred constraint trigger checks each entry's
  sum at commit, so even SQL that skips the domain can't save an unbalanced entry.
  `/maintenance/reconcile` (with `CRON_SECRET`) lists any account whose stored balance differs
  from the sum of its postings. The migration replays existing statement lines into the journal.
- **Trade-off:** the stored balance stays the source for reads and the `CHECK >= 0` guard, so
  it is a cached projection of the ledger, kept in the same transaction, rather than computed
  on every read. Each write inserts two more rows. The API contract doesn't change.

---

<p align="center">
  <a href="ARCHITECTURE.md">← Previous: Architecture</a> ·
  <a href="ENGINEERING-PRINCIPLES.md">Next: Engineering principles →</a> ·
  <a href="#top">↑ Back to top</a>
</p>
