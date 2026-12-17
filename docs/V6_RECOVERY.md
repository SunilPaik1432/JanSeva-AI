# JanSeva AI 6.0.0-rc2

## 2026-12-17 RC2 final local checkpoint

Base 559cbcc. Candidate only. No external deployment or spending. Keep old archives. [GitHub preparation](GITHUB_RELEASE.md) and [deployment guide](../deployment/FREE_TIER_DEPLOYMENT.md).

- WorkflowRun output_json stores the immutable validated graph and deadline without a schema change. POST /api/v6/workflow-runs/{id}/control?action=cancel or resume. Decide once in Human Approvals and resume from history. A legacy paused run needs replay. Deadlines are cooperative and waiting runs update at next control. Tests include cancellation from another request between nodes.
- Orchestrator no longer includes raw profile in model prompts. Opt-in disabled by default, local eligibility only, personal cache bypass, history-off generic titles. Earlier saved chat content remains untouched. Live reply with unchecked personalization showed generic scheme guidance. Review relevance and residual sensitive content before public use.
- Business Insights compares signed statement rows with scoped revenue and expense entries. Cash scenarios use historic daily averages. Ambiguous matches require manual review. No statement persistence. ERP refunds now count as outflow. Translation key reuse in chat and office. PostCSS override cleared production npm advisories. Four additional partial source reviews.
- Local evidence final-integration.log initially 51 passed, one test lookup error fixed via OpenAPI, two evaluation tests deselected. final-agents.log and final-cancel.log one pass each. Prior 500 deterministic result inherited. TypeScript, targeted lint, CI Ruff, Bandit, production build 38 pages, 225 OpenAPI paths. rc2-final-checks.log passed density, bank comparison, approval continuation, replay cancellation and Qwen stream. final-deploy.log passed manifests and real extension popup. QA container removed. No repeated PostgreSQL drills.
- Changes in backend/app agents, schemas, api and services, backend/tests/test_v6_rc2.py, frontend package lock and chat/office/business/ai-studio pages, tests/e2e/verify_v6_rc2.py, scripts and canonical ledgers. Archive via scripts/package-rc2.ps1 -Candidate rc2-final.

Next: Verify remaining official evidence, localization in context and hosted account/storage isolation before general release. Check V6_REQUIREMENTS.json for the remaining scoped gaps. Older handoff below is historical.


## RC2 local handoff 2026-12-17

See RC2_CHECKPOINT.md and V6_REQUIREMENTS.json for scope. External spend INR 0. No publication. Local Docker project janseva-ai-stack, frontend 3060, API 8060, PostgreSQL loopback 5433. Never recreate the volume. Live head f3b1c8d2e904.

Backend 51 tests then focused production startup 1. CI Ruff and Bandit clean. TypeScript, lint, Vitest 3, service worker 3, production 38 pages. Isolated Chromium RC2 workflow passed. Before final chat patch 16 viewport states and 69 route/theme pairs had no issues. Removed workflow ID zero fetch, fixed footer, chat scrolling and model label. First chat check matched seeded history. After frontend rebuild, focused fresh Copilot confirmed qwen2.5:3b at 7247 ms. Output repeated opted-in synthetic profile fields. Minimize profile disclosure before public use. No actual live quality score. Logs under evidence/rc2-* are local only. Prior 37-browser suite, all 51 MCP operations and all 25 responsibilities were not independently rerun. No external scans or live S3. RC2 source archive only.

Next: Add workflow cancellation and deadline state to WorkflowRun, check boundaries between steps and test that pending approval cannot be skipped by replay. Then verify private data removal, remaining product and banking gaps, translations in context and official sources. Use scripts/rc2-browser.ps1 with Docker and isolated QA. Read its logs for failures. Do not run scripts/check-rc2-pg.ps1 during active work because it restarts PostgreSQL.

## Historical RC1 notes only

# JanSeva AI v6.0.0-rc1 recovery and continuation

This candidate continues the working tree from `559cbcc` and preserves all earlier v5 preview files, archives and evidence. No commit, push, external deployment, submission or change to RecallSearch AI was performed. External spend remains INR 0.

## Implemented in this candidate

- **Blocking RC1 UI fixes:** top-left Dashboard switch beside the brand on the landing page; top-left Home switch in the authenticated sidebar and header fallback; full grouped navigation preserved; 768px brand clipping fixed; AI Chat renders a visible `Model:` label (`data-testid="model-used"`) outside closed execution details and the browser test waits for the latest visible assistant bubble. `verify_v5.py` uses the exact formatted gross total.
- **v6 dashboard and platform slice:** Alembic revision `c7a6e5d4f3b2` (`006_v6_platform.py`) adds `dashboard_profiles`, `dashboard_favorites`, `citizen_reminders` and `stored_objects`; `/api/v6` routes and `v6_services.py` provide profile CRUD/activation, widget layout validation, favorites, reminders, platform status and user-scoped storage; dashboard UI supports profiles, widget toggles, quick links and reminders; AppShell has a desktop Copilot link that prefills chat; Admin shows provider/storage status.
- **Provider and storage abstractions:** `AI_PROVIDER=ollama` default, deterministic fallback, optional `openai_compatible` (`HOSTED_AI_*`); `STORAGE_BACKEND=local|database|s3` with local and database tested and S3 optional via lazy `boto3`.
- **Deployment configuration:** `render.yaml`, `frontend/vercel.json`, env templates, backend dynamic `$PORT` and `/health` health check, frontend `/health` route, Secure cookie/HSTS, Permissions-Policy, public demo login gate, and `deployment/FREE_TIER_DEPLOYMENT.md`. These are configuration only; no cloud resource or URL exists.

## Measured state

- Backend: `python -m pytest -q` -> **42 passed, 34 warnings** (`evidence/v6/pytest.log`); `tests/test_v6.py` contributes 8 tests. Ruff CI selection E9/F63/F7/F82 passed. Bandit: **0 findings, 0 errors, 3 skipped**.
- Frontend: `npm run typecheck` and `npm run lint` passed; `npm test` -> **3 passed**; `npm run build` -> **38/38 static pages**.
- Browser (Chromium): `verify_janseva.py` **37/37 passed**; `verify_rc_switch.py` passed 16 guest checks plus login/dashboard/collapse/home/mobile/developer/admin/ERP flows; `verify_v5.py` passed; `verify_v6.py` passed profiles, layout persistence, favorites, reminders and Copilot; service worker policy `3/3`; contrast audit **16 viewport states / 69 route-mode pairs / 0 issues**.
- Local API: `http://127.0.0.1:8060` health `status=ok`, version `6.0.0-rc1`, SQLite connected, Ollama available with `nomic-embed-text:latest`, `qwen2.5:3b`, `qwen3:4b`; OpenAPI exposes **205 paths**; Alembic head `c7a6e5d4f3b2`.
- Frontend: `http://localhost:3060` served from the fresh build; `/health` route returns ok.
- Open items: full Ruff scan reports **1,187 findings**; PostgreSQL parity for revision 006, S3 adapter, full 23-locale translation beyond en/hi/mr, 500-case evaluation target, native wrappers, external government integrations, physical mic, Firefox/WebKit and public cloud deployment remain open/blocked. See `docs/V6_REQUIREMENTS.md` / `.json`.

## Commands (repository virtualenv)

From `backend`:

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m ruff check app --select E9,F63,F7,F82
.\.venv\Scripts\python.exe -m bandit -r app
```

From `frontend`:

```powershell
npm run lint
npm run typecheck
npm test
npm run build
```

From the repository root against an isolated seeded instance:

```powershell
$env:JANSEVA_AUDIT_DIR = "v6"
.\backend\.venv\Scripts\python.exe scripts/verify_rc_switch.py
.\backend\.venv\Scripts\python.exe tests/e2e/verify_v5.py
.\backend\.venv\Scripts\python.exe tests/e2e/verify_v6.py
.\backend\.venv\Scripts\python.exe tests/e2e/verify_janseva.py
.\backend\.venv\Scripts\python.exe scripts/verify_v4_1_visual_contrast.py
node --test tests/e2e/verify_sw.mjs
```

Start both local servers with Ollama enabled (PowerShell root):

```powershell
.\scripts\stop.ps1
$env:OLLAMA_ENABLED="true"
.\scripts\start.ps1
```

## Inspect next

1. Read `docs/V6_REQUIREMENTS.md` and `docs/V6_REQUIREMENTS.json` for PASS/PARTIAL/OPEN/EXCLUDED rows; do not infer percentages for untested scope.
2. Read `docs/V6_PROGRESS.json` and `evidence/v6/` for measured logs and screenshots.
3. Keep the local release-candidate label until open rows close and a real deployment URL is verified. Follow `deployment/FREE_TIER_DEPLOYMENT.md` only when authorized to publish.
4. Historical ledgers remain in `docs/MASTER_REQUIREMENTS_MATRIX.*`, `docs/V5_REQUIREMENTS.*`, `docs/V5_SOURCE_REVIEW.tsv`; earlier release archives in `release/` are preserved. `docs/KALNYX_V6_DRAFT.md` is a private local demo draft only.
