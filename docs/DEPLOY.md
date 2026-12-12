<a id="top"></a>

# Deploy

[← README](../README.md) · [Engineering principles](en/ENGINEERING-PRINCIPLES.md) · [Roadmap →](ROADMAP.md)

Everything runs on free tiers: Vercel (Hobby) for the front end and the API, Neon (Free) for
PostgreSQL, GitHub Actions for CI.

## 1. Database (Neon)

1. Create a Neon project ("Ledgerly", region `aws-sa-east-1`, São Paulo), database and
   role `wallet`.
2. Copy the **pooled** connection string (host contains `-pooler`).
3. Run the migrations from your machine:

   ```bash
   cd apps/api
   DATABASE_URL="<neon pooled url>" uv run alembic upgrade head
   ```

   Migrations run from a developer machine or CI, never on app startup.

## 2. API (Vercel)

1. New Vercel project from this repository (`ledgerlyapi`), **Root Directory** `apps/api`.
   Vercel detects FastAPI and finds the app in `app/main.py`. `vercel.json` runs the function
   in `gru1` (São Paulo), next to the database.
2. Environment variables:

   | Name | Value |
   |---|---|
   | `DATABASE_URL` | Neon pooled connection string (type "sensitive") |
   | `ENVIRONMENT` | `production` |
   | `CRON_SECRET` | a long random string (type "sensitive"); Vercel Cron sends it as `Authorization: Bearer ...` |
   | `MAX_WRITES_PER_HOUR` | optional, default `1000` (DECISIONS #13) |
   | `DEMO_RETENTION_HOURS` | optional, default `48` |

   `vercel.json` schedules `GET /ledgerly/api/maintenance/purge` daily at 07:00 UTC (Hobby
   allows one run a day, at some point within that hour). Without `CRON_SECRET` the route
   answers 404 and nothing is purged.

3. Deploy, then check `https://ledgerlyapi.vercel.app/ledgerly/api/health/db`.

## 3. Front end (Vercel)

1. New Vercel project from the same repository (`ledgerly`), **Root Directory** `apps/web`,
   Node 24.
2. `vercel.json` runs install and build with the pnpm version pinned in `package.json`
   (`npx pnpm@<version>`). Vercel's Corepack support only reads `packageManager` from the
   repository root, which has no `package.json`, and its default pnpm can't read this lockfile.
3. Environment variable:

   | Name | Value |
   |---|---|
   | `LEDGERLY_API_ORIGIN` | `https://ledgerlyapi.vercel.app` |

   The browser only ever calls `/ledgerly/api` on the page's own origin. When this variable is
   set at build time, a Nitro route rule forwards those calls to the API, so the app also works
   on its own domain and not only behind the lab.
4. Deploy, then check `https://ledgerlyweb.vercel.app/ledgerly/` shows "API online".

## 4. Lab proxy (`lab.esdras.tech`)

The lab is the `esdrastech-lab` Vercel project (app `apps/core/lab` in the
`esdrastech-genesis` repository). Its `next.config.mjs` creates the rewrites when these
variables are set:

| Name | Value | Forwards |
|---|---|---|
| `LAB_LEDGERLY_WEB_ORIGIN` | `https://ledgerlyweb.vercel.app` | `/ledgerly` and `/ledgerly/*` |
| `LAB_LEDGERLY_API_ORIGIN` | `https://ledgerlyapi.vercel.app` | `/ledgerly/api/*` (checked first) |

Set them in the lab project and redeploy it. Without them, `/ledgerly` answers 404. They must
also be listed in the lab's `turbo.json` task (`env`), or Turborepo hides them from the build.
The old address `lab.esdras.tech/wallet` redirects to `/ledgerly`.

## Firewall (abuse protection)

In the Vercel dashboard of every project that serves `/ledgerly/api` to browsers
(`esdrastech-lab` and `ledgerly`): **Firewall → Configure → New Rule**, "If Request Path starts
with `/ledgerly/api`", then **Rate Limit**, fixed window, 60 seconds, 60 requests, key IP, action
429. Blocked requests never start a function, so they don't count toward the Hobby plan's
function calls.

## Project settings (both projects)

- **Deployment Protection:** Vercel Authentication on previews only. Production URLs must stay
  public, because the lab forwards visitors to them.
- **Preview deployments:** off. **Skip unaffected projects:** on, so a push that only touches
  `docs/` or the other app doesn't deploy.
- Pushes to `main` can deploy Ledgerly Web to production. The API requires an explicit
  production deploy. `apps/api/vercel.json` disables automatic Git deployments for `main`.

#<a id="top"></a>

# Deploy

[← README](../README.md) · [Engineering principles](en/ENGINEERING-PRINCIPLES.md) · [Roadmap →](ROADMAP.md) budget

The Vercel Hobby plan allows 100 deployments a day per account, previews included, and the
lab and the other sites share that budget. A push to `main` can use one slot for Ledgerly Web.
An explicit production deploy of the API uses a separate slot. An Ignored Build Step still
counts toward the budget.

## Checklist after deploy

- [ ] `https://lab.esdras.tech/ledgerly/` loads and shows "API online"
- [ ] `https://lab.esdras.tech/ledgerly/docs` shows the engineering docs
- [ ] `https://lab.esdras.tech/ledgerly/api/docs` opens Swagger UI
- [ ] `https://lab.esdras.tech/ledgerly/api/health/db` returns `"database": "reachable"`
- [ ] `https://lab.esdras.tech/ledgerly/api/svg/cover?theme=dark&lang=en` renders `image/svg+xml`
- [ ] `https://lab.esdras.tech/ledgerly/api/svg/badge/status?theme=dark&lang=en` renders live status SVG
- [ ] `.../ledgerly/api/maintenance/purge` without the secret returns 404
- [ ] Cron Jobs tab of `ledgerlyapi` lists the daily purge
- [ ] No `.env` file in the repository; secrets only in Vercel

---

<p align="center">
  <a href="en/ENGINEERING-PRINCIPLES.md">← Previous: Engineering principles</a> ·
  <a href="ROADMAP.md">Next: Roadmap →</a> ·
  <a href="#top">↑ Back to top</a>
</p>
