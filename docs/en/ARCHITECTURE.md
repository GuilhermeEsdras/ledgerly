<a id="top"></a>

# Architecture

[← README](../../README.md) · **English** · [Português (Brasil)](../pt-BR/ARCHITECTURE.md) · [Español](../es/ARCHITECTURE.md) · [Decisions →](DECISIONS.md)

The same content, shorter and illustrated, is in the app at
[lab.esdras.tech/ledgerly/docs](https://lab.esdras.tech/ledgerly/docs).

## Overview

```mermaid
flowchart LR
  B[Browser] -->|/ledgerly/*| L[lab.esdras.tech<br/>Next.js proxy]
  L -->|/ledgerly/api/*| A[FastAPI<br/>Vercel Function · gru1]
  L -->|/ledgerly/*| W[Nuxt 4<br/>Vercel · gru1]
  A -->|SQLAlchemy + psycopg| D[(PostgreSQL<br/>Neon · São Paulo)]
```

- The browser only ever talks to `lab.esdras.tech`. Front end and API share one origin, so there
  is no CORS configuration in production.
- The API serves its routes under `/ledgerly/api` everywhere (locally, through the proxy and in
  production), so URLs never need rewriting and Swagger UI always finds its schema.
- Wallet data is fetched in the browser only. Server rendering delivers the page shell, so the
  web project needs no API address of its own.

## API: Clean Architecture in four rings

```mermaid
flowchart TB
  subgraph I[interfaces/http · FastAPI]
    subgraph F[infrastructure · SQLAlchemy, PostgreSQL]
      subgraph A[application · use cases, ports, idempotency]
        D[domain · Money, Account, Transaction, errors]
      end
    end
  end
```

Arrows only point inwards: each ring imports from the rings inside it, never from the outside.

```text
apps/api/app/
├─ domain/                 plain Python, no framework
│  ├─ money.py             Money (integer cents, frozen), MAX_OPERATION_CENTS
│  ├─ account.py           Account.open / deposit / withdraw, transfer(), OWNER_NAME_MAX_LENGTH
│  ├─ transaction.py       Transaction, TransactionType, DESCRIPTION_MAX_LENGTH
│  └─ errors.py            ErrorCode (the full list) and DomainError subclasses
├─ application/
│  ├─ ports.py             Protocols: AccountRepository, TransactionRepository,
│  │                       IdempotencyStore, UnitOfWork
│  ├─ idempotency.py       run_idempotent(): the transaction boundary of every write
│  └─ use_cases/           OpenAccount, GetAccount(s), Deposit, Withdraw, Transfer, ListStatement
├─ infrastructure/
│  ├─ db/                  engine (NullPool), session factory, declarative base
│  ├─ orm.py               tables; column lengths come from the domain constants
│  ├─ mappers.py           row ⇄ domain object
│  ├─ repositories.py      SQL, row locks, keyset pagination
│  └─ unit_of_work.py      one session, explicit commit and rollback
├─ interfaces/http/
│  ├─ app.py               build_api(settings, session_factory), create_app(settings)
│  ├─ deps.py              session, unit of work, IdempotentWrite dependency
│  ├─ errors.py            HTTP_STATUS: the only map from ErrorCode to status
│  ├─ schemas.py           Pydantic bodies, limits taken from the domain
│  └─ routers/             accounts, transfers, health, maintenance
├─ settings.py             Settings (pydantic-settings), read once
└─ main.py                 the only module that reads the environment
```

| Ring | Knows about | Tested by |
|---|---|---|
| Domain | nothing | `tests/unit/test_domain.py`, in microseconds |
| Application | domain, its own ports | `tests/unit/test_use_cases.py` with in-memory fakes |
| Infrastructure | application ports, SQLAlchemy | `tests/integration/` against a real PostgreSQL |
| Interfaces | everything, through dependencies | `tests/integration/` through HTTP |

### Why each piece is where it is

- **Domain errors carry a code, not an HTTP status.** `InsufficientFunds` doesn't know it becomes
  `409`; `interfaces/http/errors.py` decides that in one table. A queue worker could reuse the
  same use cases and map the same codes to retries or dead letters.
- **Ports are `typing.Protocol`.** Use cases depend on the shape of a repository, not on a class.
  The fakes in `tests/unit/fakes.py` satisfy the same protocols without inheriting anything.
- **The unit of work owns the transaction.** Repositories never commit. `run_idempotent` decides
  when a write is final, so the operation, its statement row and its idempotency record are saved
  together or not at all.
- **Settings are injected.** `create_app(settings)` receives them; only `main.py` reads the
  environment. Tests build the app with a test database URL without touching global state.

## A withdrawal, step by step

```mermaid
sequenceDiagram
  participant W as Web (ActionPanel)
  participant R as Router + IdempotentWrite
  participant I as run_idempotent
  participant U as Withdraw use case
  participant DB as PostgreSQL
  W->>R: POST /accounts/{id}/withdrawals<br/>Idempotency-Key: k1, amount_cents 4250
  R->>I: payload, operation
  I->>DB: SELECT stored response for k1
  alt key already stored
    DB-->>I: stored body
    I-->>W: same answer, Idempotent-Replayed: true
  else new key
    I->>U: run
    U->>DB: SELECT ... FOR UPDATE (account row)
    U->>U: Account.withdraw(Money) checks the balance
    U->>DB: UPDATE balance, INSERT transaction
    I->>DB: INSERT idempotency key + response
    I->>DB: COMMIT
    I-->>W: 201 transaction
  end
```

1. The form turns "42.50" into `4250` cents and sends it with the form's `Idempotency-Key`.
2. Pydantic rejects floats, booleans and amounts out of range before any use case runs.
3. A stored key returns the stored response and nothing else runs.
4. Otherwise the use case locks the account row, the domain checks the balance, and the
   repository writes the new balance and the statement row with `balance_after_cents`.
5. The key and the response are inserted in the same transaction, then it commits. A refusal
   (`409 insufficient_funds`) rolls everything back and stores nothing, so the same key can be
   retried after a deposit.

## One error shape

Every error, validation included, has the same body:

```json
{ "error": { "code": "insufficient_funds", "message": "Insufficient funds for this operation." } }
```

Validation errors add `fields: [{ "field": "body.amount_cents", "message": "..." }]`. The codes are a
`StrEnum` exposed in the OpenAPI schema, so the front end gets them as a TypeScript union and its
translations are checked against it (`satisfies Record<ApiErrorCode, string>`).

## Front end: per feature

```text
apps/web/app/
├─ shared/api/          client.ts (plain fetch, no framework), errors.ts, types.ts
├─ features/
│  ├─ accounts/         saved accounts, balances in one request, open account, account detail,
│  │                    AccountCard (3D tilt), ActionPanel, BalanceCard, StatementList
│  ├─ demo/             demo accounts, replay and race demos, "Under the hood" panel
│  └─ docs/             the /docs page content in three languages
├─ composables/         useLedgerlyApi (wiring), useRequestLog, useI18n, useTilt, toasts
├─ components/          app-wide pieces: header, marquee, black hole background, mark
├─ locales/             en.ts, pt-BR.ts, es.ts (same keys, checked by TypeScript)
├─ utils/               money, i18n, statement grouping, sparkline (pure, unit tested)
└─ types/               api.ts and api-contract.ts, generated from openapi.json
```

- Pages compose features; features own their state; `shared/api` knows nothing about Vue, so the
  client is tested with a fake `fetch`.
- The home page reads every saved balance with one `GET /accounts?ids=…` (at most 50) instead of
  one request per card.
- Saved accounts live in `localStorage` under `ledgerly_accounts`; the old `wallet_accounts` key is
  migrated once.

## API contract

```mermaid
flowchart LR
  P[Pydantic schemas<br/>+ domain constants] -->|make openapi| O[openapi.json]
  O -->|openapi-typescript| T[app/types/api.ts]
  O -->|gen-api-contract.mjs| C[app/types/api-contract.ts<br/>limits, error codes]
  T --> W[web code]
  C --> W
```

CI regenerates both files and fails if they differ from the committed ones, so changing a limit
or an error code in the domain shows up in the front end in the same pull request.

## Motion and the background

- Motion tokens in `assets/main.css` follow the Esdras Tech identity: `--ease-out`
  `cubic-bezier(0.23, 1, 0.32, 1)` and 150/250/400/700 ms. Only `transform` and `opacity` animate.
- The black hole is a Unicorn Studio WebGL scene with a pinned runtime (v1.4.29). It loads only
  when motion is allowed, Save-Data is off and WebGL works; a 10 s deadline and a lost WebGL
  context fall back to the static CSS sky.
- With `prefers-reduced-motion`, the marquee stands still, the cards don't tilt, page transitions
  are instant and the WebGL scene never downloads.

## Database connections on serverless

Vercel Functions can be paused or recycled between requests, so the API keeps no pool of its own
(`NullPool`). It connects through Neon's pooled endpoint (PgBouncer), which does the pooling on
the database side. Automatic prepared statements are off in psycopg because they don't mix with
PgBouncer's transaction mode.

---

<p align="center">
  <a href="../../README.md">← Back to README</a> ·
  <a href="DECISIONS.md">Next: Decisions →</a> ·
  <a href="#top">↑ Back to top</a>
</p>
