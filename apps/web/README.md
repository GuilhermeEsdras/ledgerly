# Ledgerly Web

Nuxt 4 + TypeScript, served under `/ledgerly/` (see `app.baseURL` in `nuxt.config.ts`).

## Commands

```bash
pnpm install
pnpm dev          # http://localhost:3000/ledgerly/ (start the API too: `make dev-api`)
pnpm lint         # ESLint
pnpm typecheck    # vue-tsc
pnpm test         # Vitest
pnpm gen:api      # regenerate app/types/api.ts from ../api/openapi.json
pnpm build
```

## Pages

- `/ledgerly/`: API status, the accounts saved in this browser, a form to open one, and a button
  that creates two demo accounts with a few movements.
- `/ledgerly/accounts/{id}`: balance with a chart of the loaded statement, deposit/withdraw/transfer
  forms, the statement grouped by day, and "Under the hood" (request log, replay, race).

## How API calls work

- Wallet data is fetched in the browser, on the same origin: `/ledgerly/api/...`. Locally, Nitro's
  dev proxy forwards to `http://localhost:8000/ledgerly/api`; in production, the lab proxy forwards
  to the API project. No environment variables are needed.
- `useLedgerlyApi()` wraps every call: typed with `app/types/api.ts` (generated from the API's
  OpenAPI schema; don't edit it by hand), turned into `ApiError` on failure, and recorded in the
  request log.
- Each form keeps one `Idempotency-Key` per operation. A failed attempt keeps the key, so a retry
  can't apply twice; success or a change to the form starts a new one.

## Note on TypeScript

TypeScript is pinned to 6.x (`pnpm-workspace.yaml` → `overrides`). TypeScript 7 has no
JavaScript API yet, which typescript-eslint, vue-tsc and openapi-typescript depend on.
