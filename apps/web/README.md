# Mini Wallet Web

Nuxt 4 + TypeScript, served under `/wallet/` (see `app.baseURL` in `nuxt.config.ts`).

## Commands

```bash
pnpm install
cp .env.example .env
pnpm dev          # http://localhost:3000/wallet/ (start the API too: `make dev-api`)
pnpm lint         # ESLint
pnpm typecheck    # vue-tsc
pnpm test         # Vitest
pnpm gen:api      # regenerate app/types/api.ts from ../api/openapi.json
pnpm build
```

## How API calls work

- **Browser:** calls `/wallet/api/...` on the same origin. Locally, Nitro's dev proxy forwards to
  `http://localhost:8000/wallet/api`; in production, the lab proxy forwards to the API project.
- **Server (SSR):** calls `NUXT_API_BASE_SERVER` directly.
- `useApiBase()` picks the right one. Response types come from `app/types/api.ts`, generated
  from the API's OpenAPI schema; don't edit that file by hand.

## Note on TypeScript

TypeScript is pinned to 6.x (`pnpm-workspace.yaml` → `overrides`). TypeScript 7 has no
JavaScript API yet, which typescript-eslint, vue-tsc and openapi-typescript depend on.
