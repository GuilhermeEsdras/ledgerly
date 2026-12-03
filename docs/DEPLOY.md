# Deploy

Everything runs on free tiers: Vercel (Hobby) for the front end and the API, Neon (Free) for
PostgreSQL, GitHub Actions for CI.

## 1. Database (Neon)

1. Create a Neon project (e.g. `mini-wallet`), region close to the Vercel functions.
2. Copy the **pooled** connection string (host contains `-pooler`).
3. Run the migrations from your machine:

   ```bash
   cd apps/api
   DATABASE_URL="<neon pooled url>" uv run alembic upgrade head
   ```

   Migrations run from a developer machine or CI, never on app startup.

## 2. API (Vercel)

1. New Vercel project from this repository, **Root Directory** `apps/api`.
   Vercel detects FastAPI and finds the app in `app/main.py`.
2. Environment variables:

   | Name | Value |
   |---|---|
   | `DATABASE_URL` | Neon pooled connection string |
   | `ENVIRONMENT` | `production` |

3. Deploy, then check `https://<api-project>.vercel.app/wallet/api/health/db`.
4. Settings → Git → **Ignored Build Step**: `git diff --quiet HEAD^ HEAD -- .`
   (skips the deploy when nothing under `apps/api` changed).

## 3. Front end (Vercel)

1. New Vercel project from the same repository, **Root Directory** `apps/web`.
2. Environment variables:

   | Name | Value |
   |---|---|
   | `NUXT_API_BASE_SERVER` | `https://<api-project>.vercel.app/wallet/api` |

3. Same **Ignored Build Step** as the API.

## 4. Lab proxy (`lab.esdras.tech`)

The `lab` repository forwards paths to each project. Add to its `vercel.json`:

```json
{ "source": "/wallet/api/:path*", "destination": "https://<api-project>.vercel.app/wallet/api/:path*" },
{ "source": "/wallet", "destination": "https://<web-project>.vercel.app/wallet/" },
{ "source": "/wallet/:path*", "destination": "https://<web-project>.vercel.app/wallet/:path*" }
```

The API rule comes first so `/wallet/api/*` doesn't fall into the front end's rule.

## Checklist after deploy

- [ ] `https://lab.esdras.tech/wallet/` loads and shows "API online"
- [ ] `https://lab.esdras.tech/wallet/api/docs` opens Swagger UI
- [ ] `https://lab.esdras.tech/wallet/api/health/db` returns `"database": "reachable"`
- [ ] No `.env` file in the repository; secrets only in Vercel
