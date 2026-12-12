<a id="top"></a>

# Ledgerly Web

[← API README](../api/README.md) · [Root README](../../README.md) · [Architecture](../../docs/en/ARCHITECTURE.md) · [Deploy →](../../docs/DEPLOY.md)

Nuxt 4 + TypeScript, served under `/ledgerly/` (see `app.baseURL` in `nuxt.config.ts`).

## Table of Contents

- [Commands](#commands)
- [Pages](#pages)
- [Structure](#structure)
- [How API calls work](#how-api-calls-work)
- [Languages](#languages)
- [Typography](#typography)
- [Motion](#motion)
- [Icons](#icons)
- [Note on TypeScript](#note-on-typescript)

## Commands

```bash
pnpm install
pnpm dev          # http://localhost:3000/ledgerly/ (start the API too: `make dev-api`)
pnpm lint         # ESLint
pnpm typecheck    # vue-tsc
pnpm test         # Vitest
pnpm gen:api      # regenerate app/types/api.ts and api-contract.ts from ../api/openapi.json
pnpm build
```

## Pages

- `/ledgerly/`: API status, the accounts saved in this browser, a form to open one, and a button
  that creates two demo accounts with a few movements.
- `/ledgerly/accounts/{id}`: balance with a chart of the loaded statement, deposit/withdraw/transfer
  forms, the statement grouped by day, and "Under the hood" (request log, replay, race).
- `/ledgerly/docs`: the engineering docs (architecture, a deposit step by step, principles,
  SOLID, stack, scaling), with content in `app/features/docs/content/`.

## Structure

| Path | Responsibility |
|---|---|
| `app/shared/api/` | `createLedgerlyClient()`: plain `fetch`, no Vue, typed from the generated schema |
| `app/features/accounts/` | Saved accounts, balances in one request, open account, account detail, cards and forms |
| `app/features/demo/` | Demo accounts, replay and race demos, "Under the hood" |
| `app/features/docs/` | The `/docs` page content in three languages, checked by one TypeScript shape |
| `app/composables/` | Wiring (`useLedgerlyApi`), request log, i18n, tilt, toasts, reduced motion |
| `app/components/` | App-wide pieces: header, technology marquee, black hole background, mark |
| `app/types/` | Generated from `../api/openapi.json`: `api.ts` (types) and `api-contract.ts` (limits, error codes) |

## How API calls work

- Wallet data is fetched in the browser, on the same origin: `/ledgerly/api/...`. Locally, Nitro's
  dev proxy forwards to `http://localhost:8000/ledgerly/api`. In production the lab proxy forwards
  them, and when `LEDGERLY_API_ORIGIN` is set at build time a Nitro route rule does the same on the
  app's own domain (Nitro matches route rules without the base URL, so the rule key is `/api/**`).
- `useLedgerlyApi()` wires the framework-free client in `app/shared/api/client.ts` to the request
  log. Calls are typed with `app/types/api.ts` (generated; don't edit it by hand), failures become
  `ApiError` with the API's error code, and form limits come from `API_LIMITS` in
  `app/types/api-contract.ts`, never from numbers typed here.
- The home page reads every saved balance with one `GET /accounts?ids=…`. Saved accounts live in
  `localStorage` under `ledgerly_accounts` (the old `wallet_accounts` key is migrated once).
- Each form keeps one `Idempotency-Key` per operation. A failed attempt keeps the key, so a retry
  can't apply twice; success or a change to the form starts a new one.

## Languages

English, Brazilian Portuguese and Spanish live in `app/locales/` (`en.ts` sets the keys;
`pt-BR.ts` and `es.ts` must match, or TypeScript fails; error messages must cover every
`ApiErrorCode`). The first visit renders in English. The header switch saves an explicit
choice in the `ledgerly_locale` cookie, and the server uses that preference on later visits.
Use `t('section.key', { name })` for text and `money(cents)` for amounts.

## Typography

Ledgerly uses the Esdras Tech type families: Geist for text and controls, Space
Grotesk for headings, and JetBrains Mono for code and technical labels. The Latin
and Latin Extended WOFF2 subsets match the Google Fonts files used by
`@esdras/ui-components/fonts`. Nuxt serves them under `/ledgerly/fonts/`, with
preload for the primary body and heading subsets. The original OFL notices are
stored alongside the fonts in `public/fonts/`.

## Motion

Tokens in `app/assets/main.css` mirror the Esdras Tech identity (`--ease-out`
`cubic-bezier(0.23, 1, 0.32, 1)`, 150/250/400/700 ms). Only `transform` and `opacity` animate. The
WebGL background (`components/BlackHoleBackground.vue`, Unicorn Studio runtime pinned to v1.4.29)
loads only with motion allowed, Save-Data off and WebGL available, and falls back to the static CSS
sky. With `prefers-reduced-motion`, the marquee stands still, cards don't tilt and transitions are
instant.

## Icons

`public/favicon.svg`, `favicon-32.png`, `favicon.ico` and `apple-touch-icon.png` use the same art
as `components/LedgerlyMark.vue`; `public/og.png` is the 1200 × 630 social preview.

## Note on TypeScript

TypeScript is pinned to 6.x (`pnpm-workspace.yaml` → `overrides`). TypeScript 7 has no
JavaScript API yet, which typescript-eslint, vue-tsc and openapi-typescript depend on.

---

<p align="center">
  <a href="../api/README.md">← Previous: API README</a> ·
  <a href="../../docs/en/ARCHITECTURE.md">Next: Architecture →</a> ·
  <a href="#top">↑ Back to top</a>
</p>
