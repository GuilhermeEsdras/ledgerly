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
  dev proxy forwards to `http://localhost:8000/ledgerly/api`. In production the lab proxy forwards
  them, and when `LEDGERLY_API_ORIGIN` is set at build time a Nitro route rule does the same on the
  app's own domain (Nitro matches route rules without the base URL, so the rule key is `/api/**`).
- `useLedgerlyApi()` wraps every call: typed with `app/types/api.ts` (generated from the API's
  OpenAPI schema; don't edit it by hand), turned into `ApiError` on failure, and recorded in the
  request log.
- Each form keeps one `Idempotency-Key` per operation. A failed attempt keeps the key, so a retry
  can't apply twice; success or a change to the form starts a new one.

## Languages

English and Brazilian Portuguese live in `app/locales/` (`en.ts` sets the keys; `pt-BR.ts` must
match, or TypeScript fails). `useI18n()` picks the language from the `ledgerly_locale` cookie or
the `Accept-Language` header, so the server renders the right one; the header switch saves the
cookie. Use `t('section.key', { name })` for text and `money(cents)` for amounts.

## Icons

`public/favicon.svg`, `favicon-32.png`, `favicon.ico` and `apple-touch-icon.png` use the same art
as `components/LedgerlyMark.vue`; `public/og.png` is the 1200 × 630 social preview.

## Note on TypeScript

TypeScript is pinned to 6.x (`pnpm-workspace.yaml` → `overrides`). TypeScript 7 has no
JavaScript API yet, which typescript-eslint, vue-tsc and openapi-typescript depend on.
