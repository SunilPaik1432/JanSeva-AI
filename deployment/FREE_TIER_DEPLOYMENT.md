# JanSeva AI v6 — INR 0 deployment configuration

## Existing cloud rollout · 2026-12-17

[Live site](https://jan-seva-ai-theta.vercel.app) · [Source](https://github.com/SunilPaik1432/JanSeva-AI)

The live baseline uses deterministic fallback. This local candidate routes consenting chat turns through the configured provider. It omits history, private tools and profile data from hosted requests. Hosted generation is buffered for redaction before SSE delivery. Live inference and restart persistence remain unverified.

Keep the existing projects and URLs. The steps below for initial provisioning apply only to fresh installations. After approval, review the exact diff, commit only candidate files and push main. Verify the Vercel build and use Render Manual Deploy for that same SHA. Keep automatic Render deployment disabled. Check /ready, log in with synthetic data, enable external AI for one public question, and verify model metadata and citations in normal and streaming chat. Repeat without consent and expect fallback. Check an existing synthetic download across the deployment. Roll back to the last working deployment if readiness fails.

Google lists a December 1, 2026 shutdown for gemini-2.5-flash and describes replacement routing. Check free access and quota privately before any hosted request. Do not enable billing. See https://ai.google.dev/gemini-api/docs/deprecations.


Historical provisioning reference follows.

## Recommended free topology

| Layer | Zero-cost option | Notes |
| --- | --- | --- |
| Frontend | Vercel Hobby (Next.js 15) | Root directory `frontend`, build `npm run build`. `frontend/vercel.json` selects the `bom1` region. |
| Backend | Render Free Web Service (Docker) | Root directory repository, Dockerfile `backend/Dockerfile`, blueprint `render.yaml`. Listens on `$PORT` and exposes `/health`. |
| Database | Neon Free PostgreSQL | Use pooled/unpooled connection string as `DATABASE_URL=postgresql+psycopg://...` with `?sslmode=require`. Automatic Alembic migration on startup. |
| Storage | `STORAGE_BACKEND=database` | Free instances have ephemeral disks. Database-backed object storage keeps uploaded platform objects across restarts. |
| AI | `AI_PROVIDER=deterministic` | Free cloud instances do not run local Ollama. Rules, RAG over seeded data, calculators and deterministic workflows still work at INR 0. Optional `openai_compatible` requires a user-supplied key and may cost money. |
| PWA | Browser install | Service worker caches only public routes. Private API/workspace requests bypass cache. |

## Steps (manual, when you choose to deploy)

1. Create a Neon free project and copy its PostgreSQL connection string.
2. Push the reviewed repository to your own Git remote (not done in this workspace).
3. In Render, create a Blueprint from `render.yaml` or a Docker web service using `backend/Dockerfile`. Set:
   - `DATABASE_URL` = Neon connection string
   - `CORS_ORIGINS` = `https://<your-vercel-project>.vercel.app` (comma-separated, no wildcard with credentials)
   - keep `SECRET_KEY` generated and private
   - Set ENABLE_PUBLIC_DEMO=false, ENABLE_ADMIN=false and SESSION_COOKIE_SECURE=true. Use a fresh database. Existing seeded accounts are not revoked by these flags. Production no longer seeds accounts.
4. Require HTTP 200 from /ready. Verify `https://<api-host>/health` returns `status=ok`, `database.connected=true`, dialect `postgresql`.
5. In Vercel, import the repository with root directory `frontend`. Set `NEXT_PUBLIC_API_URL=https://<api-host>` before building (it is inlined at build time). Deploy.
6. Update `CORS_ORIGINS` on Render to the final Vercel domain, redeploy if needed, then run the smoke flow with synthetic data.

## Production environment checklist

- `APP_ENV=production`
- `SESSION_COOKIE_SECURE=true` (adds HSTS and Secure cookie flag; requires HTTPS)
- `SECRET_KEY` long random value; never reuse the development default
- `DATABASE_URL` PostgreSQL
- `CORS_ORIGINS` exact HTTPS frontend origin(s)
- `STORAGE_BACKEND=database` on ephemeral hosts, or `s3` with optional `boto3` plus bucket credentials
- `ENABLE_PUBLIC_DEMO=false` unless intentionally running a synthetic public demo
- `AI_PROVIDER=deterministic` for strict INR 0; or `ollama` only where a local Ollama daemon is reachable

## Free-tier limits and honest caveats

- Free web instances sleep after idle time; first request is slow. In-memory rate limits reset on restart.
- Free PostgreSQL has storage/compute limits and may require periodic review; backups and restore drills are still operator responsibilities.
- No local Ollama on free cloud hosts: live model quality is unavailable unless an operator configures a hosted provider with their own credentials.
- External government partner APIs (DigiLocker, UMANG, API Setu, BHASHINI, e-Sign), paid inference, physical microphone testing and official KALNYX rules remain external/manual blockers.
- Background jobs require a separate worker process (`python -m app.job_worker`) or the default immediate-execution mode; free single-service deployments use immediate mode.
- Demo/seed data is synthetic and must not be treated as official eligibility or legal advice.

## RC2 operator checks (2026-12-17)

Use a new Neon database with a direct postgresql+psycopg:// URL including sslmode=require. Keep credentials in Render only. Startup runs migrations and seeds catalog data. Check SELECT version_num FROM alembic_version returns f3b1c8d2e904. Render supplies RENDER_EXTERNAL_HOSTNAME. For custom domains set TRUSTED_HOSTS to comma-separated API hostnames without schemes. Keep AI_PROVIDER=deterministic, OLLAMA_ENABLED=false and STORAGE_BACKEND=database. Use an independent generated signing key of at least 32 characters. Verify registration, authenticated reload, cross-account download denial, sign-out and document retrieval after restart using disposable data. Cookies are SameSite=Lax. Test bearer sessions across unrelated origins before public use. Do not accept private uploads until persistence and ownership pass on the deployed host.

[Render Free](https://render.com/docs/free) sleeps after 15 idle minutes and has ephemeral storage. [Vercel Hobby](https://vercel.com/docs/plans/hobby) is for personal noncommercial use. Check [Neon Free](https://neon.com/pricing) compute and storage allowances at provisioning. Stay on free plans and stop if payment is required. The live baseline passed readiness.
