# Deploy

Everything runs on free tiers: Vercel (Hobby) for the front end and the API, Neon (Free) for
PostgreSQL, GitHub Actions for CI.

## 1. Database (Neon)

1. Create a Neon project ("Mini Wallet", region `aws-sa-east-1`, São Paulo), database and
   role `wallet`.
2. Copy the **pooled** connection string (host contains `-pooler`).
3. Run the migrations from your machine:

   ```bash
   cd apps/api
   DATABASE_URL="<neon pooled url>" uv run alembic upgrade head
   ```

   Migrations run from a developer machine or CI, never on app startup.

## 2. API (Vercel)

1. New Vercel project from this repository (`miniwalletapi`), **Root Directory** `apps/api`.
   Vercel detects FastAPI and finds the app in `app/main.py`. `vercel.json` runs the function
   in `gru1` (São Paulo), next to the database.
2. Environment variables:

   | Name | Value |
   |---|---|
   | `DATABASE_URL` | Neon pooled connection string (type "sensitive") |
   | `ENVIRONMENT` | `production` |

3. Deploy, then check `https://<api-project>.vercel.app/wallet/api/health/db`.

## 3. Front end (Vercel)

1. New Vercel project from the same repository (`miniwallet`), **Root Directory** `apps/web`,
   Node 24.
2. `vercel.json` runs install and build with the pnpm version pinned in `package.json`
   (`npx pnpm@<version>`). Vercel's Corepack support only reads `packageManager` from the
   repository root, which has no `package.json`, and its default pnpm can't read this lockfile.
   The front end needs no environment variables: it only calls `/wallet/api` on its own origin.
3. Deploy, then check `https://<web-project>.vercel.app/wallet/`. The page loads; "API online"
   only shows through the lab, where `/wallet/api` exists.

## 4. Lab proxy (`lab.esdras.tech`)

The lab is the `esdrastech-lab` Vercel project (app `apps/core/lab` in the
`esdrastech-new-genesis` repository). Its `next.config.mjs` creates the rewrites when these
variables are set:

| Name | Value | Forwards |
|---|---|---|
| `LAB_WALLET_WEB_ORIGIN` | `https://miniwalletapp.vercel.app` | `/wallet` and `/wallet/*` |
| `LAB_WALLET_API_ORIGIN` | `https://miniwalletapi.vercel.app` | `/wallet/api/*` (checked first) |

Set them in the lab project and redeploy it. Without them, `/wallet` answers 404. They must
also be listed in the lab's `turbo.json` task (`env`), or Turborepo hides them from the build.

## Project settings (both projects)

- **Deployment Protection:** Vercel Authentication on previews only. Production URLs must stay
  public, because the lab forwards visitors to them.
- **Preview deployments:** off. **Skip unaffected projects:** on, so a push that only touches
  `docs/` or the other app doesn't deploy.
- Pushes to `main` deploy to production.

## Deploy budget

The Vercel Hobby plan allows 100 deployments a day per account, previews included, and the
lab and the other sites share that budget. Each push to `main` here costs up to two (API and
web). An Ignored Build Step still counts as a deployment, so it doesn't save budget.

## Checklist after deploy

- [ ] `https://lab.esdras.tech/wallet/` loads and shows "API online"
- [ ] `https://lab.esdras.tech/wallet/api/docs` opens Swagger UI
- [ ] `https://lab.esdras.tech/wallet/api/health/db` returns `"database": "reachable"`
- [ ] No `.env` file in the repository; secrets only in Vercel
