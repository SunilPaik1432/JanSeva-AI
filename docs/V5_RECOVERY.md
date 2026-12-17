# JanSeva AI v5.0.0 preview

This local candidate continues 559cbcc. The nine files inherited from the interrupted implementation were archived before editing in evidence/pre-v5-20261217045631.zip. Extract into a separate checkout of that commit for comparison. No branch, commit or tag was created.

## Reproduction

Use the repository setup instructions and scripts/start.ps1. The browser opens on port 3060 and the API on 8060. For an existing installation, back up the database, uploads and vault key together before migrating. From backend with the repository environment active, run the following.

~~~powershell
python -m alembic upgrade head
python -m pytest -q
python -m ruff check app --select E9,F63,F7,F82
python -m bandit -r app
~~~

Run python -m app.job_worker in another terminal after migration for deferred jobs. The --once option processes at most one queued item. The API defaults to immediate execution. Running jobs become eligible for recovery after 15 minutes. A deployment with jobs lasting longer needs lease renewal before scaling. The worker is separate from Compose.

The MCP command is python -m app.tools.mcp_stdio_server. User-scoped tools require JANSEVA_MCP_TOKEN set privately in the server process to a current bearer token for the account named in the request. Never include a token in a prompt, a repository file or a release archive.

Run npm ci in frontend for a fresh installation. Use npm run typecheck, npm run lint, npm test and npm run build sequentially. Run the following from the project root against an isolated, seeded test instance with no real records. Browser tests create and edit synthetic data.

~~~powershell
$env:JANSEVA_AUDIT_DIR = "v5"
.\backend\.venv\Scripts\python.exe tests/e2e/verify_v5.py
.\backend\.venv\Scripts\python.exe tests/e2e/verify_janseva.py
.\backend\.venv\Scripts\python.exe scripts/verify_v4_1_visual_contrast.py
~~~

## What was measured

- Pytest passed 32 tests with 26 warnings. The repository CI selection passed. The full Ruff scan reports 1,106 findings, including typing modernization and FastAPI dependency defaults. Bandit reported zero findings and zero scan errors. The bearer token-type string is documented inline as a protocol label.
- A disposable PostgreSQL 16 container reached revision e91b34a7c210, then a fresh container migrated through b7198fa2d105 and seeded 105 records. The prior 42 verified flags are inherited. The remaining 63 include a synthetic example and the 62 new entries. The separate deployment/compose.qa.yml smoke test built the API and web images sequentially and reached healthy startup. The API returned 105 records and 51 tools. The Office route returned HTTP 200. No v5 restore drill was completed.
- The production Next.js build generated 37 static pages. TypeScript, ESLint and three Vitest tests passed. Chromium passed 37 end-to-end checks with local inference disabled. A separate browser test saved a spreadsheet, downloaded and read the CSV, checked a claim warning, and calculated GST. The two themes passed 16 viewport and 67 route checks. Three independent service worker policy tests passed with node --test tests/e2e/verify_sw.mjs. The audit covers selected text and overflow only. It cannot certify WCAG conformance.
- Admin evaluation returned 250 passes. The suite checks 105 catalog records, 105 URL formats, nine deterministic behavior checks and 31 keyword lookups. These are generated checks over seeded data. They do not measure model accuracy or prove that a portal is current. The 25 directory entries describe application capabilities. The stdio registry contains 51 tools. Endpoint existence and registration do not prove all tool behaviors.
- The final tax and seed-copy edits were covered by the backend run. The browser session used the preceding backend snapshot. New seed data is insert-only. Existing databases containing earlier preview records need a separate review to reconcile verification flags without overwriting administrator edits.

## Limits and privacy

Use synthetic data only. Demo credentials are shared. Office content and job summaries are stored in the application database. They do not inherit encryption from the upload vault. Only share with a known local account. Revocation prevents future API access but cannot retract files already downloaded. Email ownership proof, checklist recipient views and comprehensive collaborator conflict handling remain open.

The office editor stores text and grids. It exports DOCX or CSV. It cannot round-trip arbitrary Office files. PDF redaction rebuilds extracted text and discards images, layout, signatures and unsupported glyphs. Inspect each page before use. The custom-term test searches the generated text layer. It cannot certify all sensitive information has been removed. Claim retrieval is a screening aid. Confirm decisions with the responsible authority.

The tax comparison targets resident individuals under 60 with ordinary slab income, excluding surcharge and special rates. AY 2026–27 marginal relief uses [Income Tax Department guidance](https://wm.incometaxindia.gov.in/w/resident-benefits-allowable). No personal tax advice or filing is provided.

## Release status

Retain preview status until completion of the open rows in V5_REQUIREMENTS.md. No cloud deployment, submission, push, paid service, production migration or change to RecallSearch AI was requested or performed. See KALNYX_V5_DRAFT.md for a local demo outline.
