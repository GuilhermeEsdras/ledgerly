import type { DocsContent } from './types'

export const docsEn: DocsContent = {
  title: 'How Ledgerly is built',
  lead: 'A small wallet with the habits of a large codebase: business rules that know nothing about the web or the database, one source of truth for every number and error code, and tests that prove money never appears or disappears.',
  tocLabel: 'On this page',
  repoLabel: 'Full version with code and diagrams on GitHub',
  toc: {
    architecture: 'Architecture',
    flow: 'A deposit, step by step',
    principles: 'Principles',
    solid: 'SOLID',
    stack: 'Stack',
    scale: 'Scaling to millions',
  },

  architecture: {
    title: 'Clean Architecture, in four rings',
    lead: 'The API is split by how likely each part is to change. Business rules change least, so they sit in the middle and depend on nothing; frameworks and databases change most, so they sit outside and plug in.',
    layers: [
      {
        name: 'Domain',
        path: 'apps/api/app/domain/',
        role: 'Money in integer cents, Account with deposit and withdraw, transfers, business errors. Plain Python: no FastAPI, no SQLAlchemy.',
      },
      {
        name: 'Application',
        path: 'apps/api/app/application/',
        role: 'Use cases (OpenAccount, Deposit, Withdraw, Transfer, ListStatement), the ports they need (repository and unit-of-work interfaces) and idempotency.',
      },
      {
        name: 'Infrastructure',
        path: 'apps/api/app/infrastructure/',
        role: 'PostgreSQL through SQLAlchemy: tables, row locks, mappers between rows and domain objects, the unit of work with explicit commit and rollback.',
      },
      {
        name: 'Interfaces',
        path: 'apps/api/app/interfaces/http/',
        role: 'FastAPI routes, Pydantic schemas, the single map from error code to HTTP status. Thin: parse, call one use case, answer.',
      },
    ],
    rule: 'The dependency rule: arrows only point inwards. The domain imports nothing from the outer rings, so it can be tested in microseconds and reused by a CLI or a queue worker unchanged.',
  },

  flow: {
    title: 'A deposit, step by step',
    lead: 'What happens between the click and the new balance on screen.',
    steps: [
      {
        title: 'The form keeps one key per operation',
        text: 'Each deposit form holds an Idempotency-Key. A failed attempt keeps it, so a retry after a timeout can never run twice.',
        path: 'apps/web/app/features/accounts/components/ActionPanel.vue',
      },
      {
        title: 'A typed client sends it',
        text: 'The plain fetch client builds the request from types generated from the API schema and reports it to the request log.',
        path: 'apps/web/app/shared/api/client.ts',
      },
      {
        title: 'The route only translates',
        text: 'FastAPI validates the body against the domain limits and hands a command to the Deposit use case.',
        path: 'apps/api/app/interfaces/http/routers/accounts.py',
      },
      {
        title: 'The row is locked',
        text: 'SELECT … FOR UPDATE holds the account row until commit, so a simultaneous request waits and then sees the new balance.',
        path: 'apps/api/app/infrastructure/repositories.py',
      },
      {
        title: 'The domain applies the rule',
        text: 'Account.deposit adds Money and returns the statement line with the balance after it.',
        path: 'apps/api/app/domain/account.py',
      },
      {
        title: 'One transaction saves everything',
        text: 'The movement, the statement line and the idempotency record commit together, or nothing does.',
        path: 'apps/api/app/application/idempotency.py',
      },
    ],
  },

  principles: {
    title: 'Principles, in plain words',
    lead: 'Names that sound academic for habits that save real time. Each one points to the file where you can see it.',
    items: [
      {
        name: 'SSOT · Single Source of Truth',
        plain: 'Every fact lives in exactly one place; everything else reads it. When the operation limit changes, one constant changes and the database, the API schema and the browser follow.',
        where: [
          { path: 'apps/api/app/domain/money.py', note: 'MAX_OPERATION_CENTS, the limit' },
          { path: 'apps/web/app/types/api-contract.ts', note: 'the same limit, generated for the browser' },
          { path: 'apps/web/app/types/api.ts', note: 'every API type, generated from OpenAPI' },
        ],
      },
      {
        name: 'DRY · Don’t Repeat Yourself',
        plain: 'Not “no two lines alike”, but “no two places to update for one change”. Error codes map to HTTP statuses once; idempotency wraps every write once.',
        where: [
          { path: 'apps/api/app/interfaces/http/errors.py', note: 'the only error → status map' },
          { path: 'apps/api/app/interfaces/http/deps.py', note: 'IdempotentWrite, shared by all writes' },
        ],
      },
      {
        name: 'KISS · Keep It Simple',
        plain: 'The simplest thing that is still correct. One Postgres, row locks instead of a distributed lock service, keyset pagination instead of a search engine.',
        where: [
          { path: 'apps/api/app/application/use_cases/statement.py', note: 'pagination with one extra row' },
        ],
      },
      {
        name: 'YAGNI · You Aren’t Gonna Need It',
        plain: 'Build for today’s requirement and leave a clear door for tomorrow’s. No queue, cache or event bus until a number says they are needed; the scaling section lists the door for each.',
        where: [{ path: 'docs/ROADMAP.md', note: 'what is deliberately left for later' }],
      },
      {
        name: 'Clean Code',
        plain: 'Names say what, comments say why. Small functions, no magic numbers, errors with stable codes instead of strings to parse.',
        where: [
          { path: 'apps/api/app/domain/errors.py', note: 'ErrorCode, an enum clients can rely on' },
          { path: 'apps/web/app/composables/useTilt.ts', note: 'a comment that explains a decision' },
        ],
      },
      {
        name: 'Clean Architecture',
        plain: 'Business rules in the middle, details at the edges, dependencies pointing inwards. Swapping FastAPI or SQLAlchemy would touch one ring, never the domain.',
        where: [
          { path: 'apps/api/app/application/ports.py', note: 'the interfaces the core owns' },
          { path: 'apps/api/tests/unit/fakes.py', note: 'the proof: use cases run on dictionaries' },
        ],
      },
    ],
  },

  solid: {
    title: 'SOLID, letter by letter',
    lead: 'Five rules for code that is easy to change. Here is where each one shows up in this repository.',
    items: [
      {
        letter: 'S',
        name: 'Single Responsibility',
        plain: 'One reason to change per module. The HTTP client only talks to the API; the request log only remembers requests.',
        where: { path: 'apps/web/app/shared/api/client.ts', note: 'no Vue, no state, just requests' },
      },
      {
        letter: 'O',
        name: 'Open/Closed',
        plain: 'Add behavior without editing what works. A new error code is a new line in the enum and the map; no handler changes.',
        where: { path: 'apps/api/app/interfaces/http/errors.py', note: 'HTTP_STATUS' },
      },
      {
        letter: 'L',
        name: 'Liskov Substitution',
        plain: 'Any implementation of a port can replace another. The in-memory fakes and the SQLAlchemy repositories pass the same use-case tests.',
        where: { path: 'apps/api/tests/unit/fakes.py', note: 'FakeUnitOfWork' },
      },
      {
        letter: 'I',
        name: 'Interface Segregation',
        plain: 'Small interfaces. Accounts, transactions and idempotency are three ports, not one giant “database” object.',
        where: { path: 'apps/api/app/application/ports.py', note: 'AccountRepository, TransactionRepository, IdempotencyStore' },
      },
      {
        letter: 'D',
        name: 'Dependency Inversion',
        plain: 'High-level rules depend on abstractions they own; the database adapter implements them.',
        where: { path: 'apps/api/app/infrastructure/unit_of_work.py', note: 'SqlAlchemyUnitOfWork implements UnitOfWork' },
      },
    ],
  },

  stack: {
    title: 'The stack, and why each piece is here',
    lead: 'No tool was picked to fill a logo wall. Each one solves a problem the code actually has.',
    labels: {
      why: 'Why',
      where: 'Where',
      solves: 'Real problem it solves',
      usedBy: 'Same technique in the wild',
      scale: 'At millions of users',
    },
    items: [
      {
        name: 'PostgreSQL',
        why: 'Transactions, row locks and CHECK constraints are what keep money correct.',
        where: 'apps/api/app/infrastructure/orm.py',
        snippet: 'CheckConstraint("balance_cents >= 0", name="balance_not_negative")',
        solves: 'Two withdrawals at the same instant can’t both pass the balance check.',
        usedBy: 'Notion and Instagram have written publicly about running PostgreSQL at scale.',
        scale: 'Read replicas for statements, partitioning the transactions table by month, sharding by account id.',
      },
      {
        name: 'Idempotency keys',
        why: 'Networks time out; clients retry. Without a key, a retry can charge twice.',
        where: 'apps/api/app/application/idempotency.py',
        snippet: 'if key is not None and (stored := uow.idempotency.get(key)) is not None:\n    return _replay(stored, fingerprint)',
        solves: 'A retried deposit returns the first answer instead of depositing again.',
        usedBy: 'Stripe and Adyen document the Idempotency-Key header in their payment APIs.',
        scale: 'Expire old keys with a scheduled job; keep the key table on the same shard as the account.',
      },
      {
        name: 'FastAPI + Pydantic',
        why: 'Typed request validation and an OpenAPI schema generated from the code itself.',
        where: 'apps/api/app/interfaces/http/schemas.py',
        snippet: 'AmountCents = Annotated[StrictInt, Field(gt=0, le=MAX_OPERATION_CENTS)]',
        solves: '10.5 or "10" never reach the business rules; the browser gets types for free.',
        usedBy: 'FastAPI’s documentation cites production use at Microsoft, Uber and Netflix.',
        scale: 'Stateless processes scale horizontally behind a load balancer; Vercel already runs one per request.',
      },
      {
        name: 'SQLAlchemy 2 + Alembic',
        why: 'Explicit SQL control (FOR UPDATE, RETURNING) with reviewed, versioned migrations.',
        where: 'apps/api/app/infrastructure/repositories.py',
        snippet: 'select(AccountRow).where(AccountRow.id == account_id).with_for_update()',
        solves: 'The schema evolves with a reviewable history; tests build it from the real migrations.',
        usedBy: 'SQLAlchemy’s site lists organizations such as Yelp, Reddit and Dropbox.',
        scale: 'Zero-downtime migrations in expand/contract steps; one engine per shard or replica.',
      },
      {
        name: 'Neon + PgBouncer',
        why: 'Serverless functions open many short connections; a pooler absorbs them.',
        where: 'apps/api/app/infrastructure/db/engine.py',
        snippet: 'create_engine(url, poolclass=NullPool, connect_args={"prepare_threshold": None})',
        solves: 'Cold functions don’t exhaust Postgres connection slots.',
        usedBy: 'Neon’s pooled connection string runs PgBouncer in transaction mode.',
        scale: 'Bigger compute, autoscaling, and read replicas, each behind its own pooled endpoint.',
      },
      {
        name: 'Nuxt 4 + Vue + TypeScript',
        why: 'Server-rendered first paint in the right language, then a reactive app.',
        where: 'apps/web/app/features/',
        snippet: 'export type Account = components["schemas"]["AccountOut"]',
        solves: 'API changes break the build, not the user: types come from the OpenAPI schema.',
        usedBy: 'GitLab builds its front end with Vue; Stripe publishes an OpenAPI spec for its SDKs.',
        scale: 'Static assets on a CDN, data fetched per user; split features into lazy routes as they grow.',
      },
      {
        name: 'Keyset pagination',
        why: 'OFFSET gets slower with every page and shifts rows when new ones arrive.',
        where: 'apps/api/app/application/use_cases/statement.py',
        snippet: 'rows = list_page(account_id, limit=limit + 1, before=before)',
        solves: 'Page 1000 costs the same as page 1, and no transaction shows up twice.',
        usedBy: 'Stripe (starting_after) and Slack (cursor) paginate their APIs with cursors.',
        scale: 'The (account_id, id) index keeps it an index range scan at any table size.',
      },
      {
        name: 'Vercel + GitHub Actions + Docker',
        why: 'Every push is linted, type-checked and tested against a real Postgres; deploys are explicit.',
        where: '.github/workflows/',
        snippet: 'uv run pytest   # against postgres:17 as a CI service',
        solves: 'A broken migration or a stale OpenAPI file fails CI before production.',
        usedBy: 'Running tests against the real database engine is standard practice in fintech CI.',
        scale: 'Preview environments per pull request with a Neon branch per preview.',
      },
    ],
  },

  scale: {
    title: 'From a demo to millions of accounts',
    lead: 'What would change, in the order the numbers would ask for it. None of it is built yet, on purpose (YAGNI), but every step has a place to plug in.',
    items: [
      {
        name: 'Transactional outbox',
        text: 'Write an “event” row in the same transaction as the movement; a worker publishes it to a queue. Notifications and analytics never miss or duplicate a movement.',
      },
      {
        name: 'Queues for slow work',
        text: 'Emails, webhooks and reports leave the request path. A use case stays the same; only who calls it changes.',
      },
      {
        name: 'Read replicas',
        text: 'Statements and balances for display read from replicas; writes and locks stay on the primary.',
      },
      {
        name: 'Partitioning and sharding',
        text: 'Partition transactions by month; shard by account id when one primary is not enough. Transfers across shards then need a saga or a ledger service.',
      },
      {
        name: 'Double-entry ledger',
        text: 'Every movement becomes balanced debit and credit entries, the model banks use. The current statement lines are already append-only, the first step.',
      },
    ],
    note: 'Ledgerly is a portfolio project with demo money. The techniques are real; the scale numbers are not measured here.',
  },
}
