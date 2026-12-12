<a id="top"></a>

# Engineering principles

[← Decisions](DECISIONS.md) · **English** · [Português (Brasil)](../pt-BR/ENGINEERING-PRINCIPLES.md) · [Español](../es/ENGINEERING-PRINCIPLES.md) · [Deploy →](../DEPLOY.md)

Names that sound academic for habits that save real time. Every principle below points to the
file where you can see it working. A shorter, illustrated version is in the app at
[lab.esdras.tech/ledgerly/docs](https://lab.esdras.tech/ledgerly/docs).

## Principles

### SSOT · Single Source of Truth

Every fact lives in exactly one place; everything else reads it.

```mermaid
flowchart LR
  M["domain/money.py<br/>MAX_OPERATION_CENTS"] --> S["schemas.py<br/>Field(le=MAX_OPERATION_CENTS)"]
  S --> O[openapi.json]
  O --> C["web: API_LIMITS.amountMaxCents"]
  M --> DB["orm.py<br/>column lengths"]
```

- `apps/api/app/domain/money.py`, `account.py`, `transaction.py`: the limits (`MAX_OPERATION_CENTS`,
  `OWNER_NAME_MAX_LENGTH`, `DESCRIPTION_MAX_LENGTH`).
- `apps/web/app/types/api-contract.ts`: the same limits and the error codes, generated.
- **Real problem:** in 0.1 the browser had `maxlength="60"` and the API had `max_length=60` in
  different files. Changing one would have let the form accept names the API refuses.

### DRY · Don't Repeat Yourself

Not "no two lines alike", but "no two places to update for one change".

- `apps/api/app/interfaces/http/errors.py`: the only map from error code to HTTP status, used by
  the exception handler and by the OpenAPI `responses` of every route.
- `apps/api/app/interfaces/http/deps.py`: `IdempotentWrite`, one dependency shared by every write
  route, which derives the endpoint and the status from the route itself.

```python
# routers/accounts.py: the route only translates; IdempotentWrite does the rest.
def deposit(account_id: uuid.UUID, body: MovementCreate, write: IdempotentDep) -> JSONResponse:
    command = MovementCommand(account_id, body.amount_cents, body.description)
    return write(body, lambda: TransactionOut.from_domain(Deposit(write.uow)(command)))
```

### KISS · Keep It Simple

The simplest thing that is still correct: one PostgreSQL, row locks instead of a distributed lock
service, keyset pagination instead of a search engine, a small fetch client instead of a data
library. See `apps/api/app/application/use_cases/statement.py` (one extra row tells whether there
is a next page).

### YAGNI · You Aren't Gonna Need It

Build for today's requirement and leave a clear door for tomorrow's. There is no queue, cache or
event bus, because no number asks for them yet. The [scaling section](#from-a-demo-to-millions)
lists the door each one would use, and [ROADMAP.md](../ROADMAP.md) lists what is left on purpose.

### Clean Code

Names say what, comments say why. Small functions, no magic numbers, stable error codes instead of
strings to parse.

- `apps/api/app/domain/errors.py`: `ErrorCode`, an enum clients can rely on.
- `apps/web/app/composables/useTilt.ts`: comments explain decisions (why rAF, why off for coarse
  pointers), not what the next line does.

### Clean Architecture

Business rules in the middle, details at the edges, dependencies pointing inwards. Swapping FastAPI
or SQLAlchemy would touch one ring, never the domain. See [Architecture](ARCHITECTURE.md).

```mermaid
flowchart LR
  H[interfaces/http] --> A[application]
  F[infrastructure] --> A
  A --> D[domain]
  F -. implements ports of .-> A
```

## SOLID, letter by letter

| Letter | Rule | Where |
|---|---|---|
| **S** · Single Responsibility | One reason to change per module. The HTTP client only talks to the API; the request log only remembers requests. | `apps/web/app/shared/api/client.ts`, `apps/web/app/composables/useRequestLog.ts` |
| **O** · Open/Closed | Add behavior without editing what works. A new error is one enum member and one line in the status map; no handler changes. | `apps/api/app/interfaces/http/errors.py` |
| **L** · Liskov Substitution | Any implementation of a port can replace another. In-memory fakes and SQLAlchemy repositories pass the same use-case tests. | `apps/api/tests/unit/fakes.py` |
| **I** · Interface Segregation | Small interfaces: accounts, transactions and idempotency are three ports, not one "database" object. | `apps/api/app/application/ports.py` |
| **D** · Dependency Inversion | High-level rules depend on abstractions they own; the database adapter implements them. | `apps/api/app/infrastructure/unit_of_work.py` |

```python
# application/ports.py: the core owns the interface...
class UnitOfWork(Protocol):
    accounts: AccountRepository
    transactions: TransactionRepository
    idempotency: IdempotencyStore
    def commit(self) -> None: ...
    def rollback(self) -> None: ...

# infrastructure/unit_of_work.py: ...the outer ring implements it.
class SqlAlchemyUnitOfWork:
    def __init__(self, session: Session) -> None:
        self.accounts = SqlAlchemyAccountRepository(session)
        ...
```

## The stack, and why each piece is here

No tool was picked to fill a logo wall. Each one solves a problem the code actually has.

### PostgreSQL

- **Why:** transactions, row locks and `CHECK` constraints are what keep money correct.
- **Where:** `apps/api/app/infrastructure/orm.py`, `repositories.py`.
- **Snippet:** `CheckConstraint("balance_cents >= 0", name="balance_not_negative")`
- **Real problem:** two withdrawals at the same instant can't both pass the balance check.
- **Same technique in the wild:** Notion and Instagram have written publicly about running
  PostgreSQL at scale.
- **At millions of users:** read replicas for statements, the transactions table partitioned by
  month, sharding by account id.

### Idempotency keys

- **Why:** networks time out; clients retry. Without a key, a retry can charge twice.
- **Where:** `apps/api/app/application/idempotency.py`.
- **Snippet:**

  ```python
  if key is not None and (stored := uow.idempotency.get(key)) is not None:
      return _replay(stored, fingerprint)
  ```

- **Real problem:** a retried deposit returns the first answer instead of depositing again.
- **Same technique in the wild:** Stripe and Adyen document the `Idempotency-Key` header in their
  payment APIs.
- **At millions of users:** expire old keys with a scheduled job; keep the key table on the same
  shard as the account.

### FastAPI + Pydantic

- **Why:** typed request validation and an OpenAPI schema generated from the code itself.
- **Where:** `apps/api/app/interfaces/http/schemas.py`.
- **Snippet:** `AmountCents = Annotated[StrictInt, Field(gt=0, le=MAX_OPERATION_CENTS)]`
- **Real problem:** `10.5` or `"10"` never reach the business rules; the browser gets types for free.
- **Same technique in the wild:** FastAPI's documentation cites production use at Microsoft, Uber
  and Netflix.
- **At millions of users:** stateless processes scale horizontally behind a load balancer; Vercel
  already runs one per request.

### SQLAlchemy 2 + Alembic

- **Why:** explicit SQL control (`FOR UPDATE`, `RETURNING`) with reviewed, versioned migrations.
- **Where:** `apps/api/app/infrastructure/repositories.py`, `apps/api/alembic/`.
- **Snippet:** `select(AccountRow).where(AccountRow.id == account_id).with_for_update()`
- **Real problem:** the schema evolves with a reviewable history; tests build it from the real
  migrations, and `alembic check` proves the models and migrations agree.
- **Same technique in the wild:** SQLAlchemy's site lists organizations such as Yelp, Reddit and
  Dropbox.
- **At millions of users:** zero-downtime migrations in expand/contract steps; one engine per
  shard or replica.

### Neon + PgBouncer

- **Why:** serverless functions open many short connections; a pooler absorbs them.
- **Where:** `apps/api/app/infrastructure/db/engine.py`.
- **Snippet:** `create_engine(url, poolclass=NullPool, connect_args={"prepare_threshold": None})`
- **Real problem:** cold functions don't exhaust PostgreSQL's connection slots.
- **Same technique in the wild:** Neon's pooled connection string runs PgBouncer in transaction mode.
- **At millions of users:** bigger compute, autoscaling and read replicas, each behind its own
  pooled endpoint.

### Nuxt 4 + Vue + TypeScript

- **Why:** a server-rendered first paint in the right language, then a reactive app.
- **Where:** `apps/web/app/features/`, `apps/web/app/shared/api/`.
- **Snippet:** `export type Account = components['schemas']['AccountOut']`
- **Real problem:** API changes break the build, not the user, because types come from the
  OpenAPI schema.
- **Same technique in the wild:** GitLab builds its front end with Vue; Stripe publishes an OpenAPI
  spec for its SDKs.
- **At millions of users:** static assets on a CDN, data fetched per user; features split into
  lazy routes as they grow.

### Keyset pagination

- **Why:** `OFFSET` gets slower with every page and shifts rows when new ones arrive.
- **Where:** `apps/api/app/application/use_cases/statement.py`.
- **Snippet:** `rows = list_page(account_id, limit=limit + 1, before=before)`
- **Real problem:** page 1000 costs the same as page 1, and no transaction shows up twice.
- **Same technique in the wild:** Stripe (`starting_after`) and Slack (`cursor`) paginate their
  APIs with cursors.
- **At millions of users:** the `(account_id, id)` index keeps it an index range scan at any size.

### Vercel + GitHub Actions + Docker

- **Why:** every push is linted, type-checked and tested against a real PostgreSQL.
- **Where:** `.github/workflows/`, `docker-compose.yml`.
- **Snippet:** `uv run pytest   # against postgres:17 as a CI service`
- **Real problem:** a broken migration or a stale OpenAPI file fails CI before production.
- **Same technique in the wild:** running tests against the real database engine is standard
  practice in payment teams.
- **At millions of users:** a preview environment per pull request with a Neon branch each.

## From a demo to millions

What would change, in the order the numbers would ask for it. None of it is built yet, on purpose
(YAGNI), but every step has a place to plug in.

```mermaid
flowchart LR
  API[FastAPI] -->|one transaction| PG[(Primary)]
  PG -->|outbox rows| WK[Outbox worker]
  WK --> Q[[Queue]]
  Q --> N[Notifications]
  Q --> AN[Analytics]
  PG -.replication.-> R1[(Read replica)]
  API -->|statements| R1
```

1. **Transactional outbox.** Write an "event" row in the same transaction as the movement; a worker
   publishes it to a queue. Notifications and analytics never miss or duplicate a movement. The
   unit of work already gives the single transaction the outbox needs.
2. **Queues for slow work.** Emails, webhooks and reports leave the request path. A use case stays
   the same; only who calls it changes.
3. **Read replicas.** Statements and balances for display read from replicas; writes and locks stay
   on the primary. The repository ports make that a second adapter, not a rewrite.
4. **Partitioning and sharding.** Partition transactions by month; shard by account id when one
   primary is not enough. Transfers across shards then need a saga or a ledger service.
5. **Double-entry ledger.** Every movement becomes balanced debit and credit entries, the model
   banks use. Today's statement rows are already append-only, the first step.

> Ledgerly is a portfolio project with demo money. The techniques are real; the scale numbers are
> not measured here.

---

<p align="center">
  <a href="DECISIONS.md">← Previous: Decisions</a> ·
  <a href="../DEPLOY.md">Next: Deploy →</a> ·
  <a href="#top">↑ Back to top</a>
</p>
