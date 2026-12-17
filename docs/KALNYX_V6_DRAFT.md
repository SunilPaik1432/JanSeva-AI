# KALNYX KX-005 - JanSeva AI v6 draft

**Private draft for Sunil Paik**
Version 6.0.0-rc2 - External spend INR 0 - Live baseline, local candidate

[Live site](https://jan-seva-ai-theta.vercel.app) · [Source](https://github.com/SunilPaik1432/JanSeva-AI)

The live baseline uses deterministic fallback. This local candidate routes consenting chat turns through the configured provider. It omits history, private tools and profile data from hosted requests. Hosted generation is buffered for redaction before SSE delivery. Live inference and restart persistence remain unverified.

Next.js and React provide the interface on Vercel. FastAPI on Render runs retrieval, eligibility rules and workflows. SQLAlchemy connects to Neon PostgreSQL. See TEST_REPORT.md for evidence and docs/DEPLOYMENT_GUIDE.md for installation.

JanSeva AI is an independent citizen-services workspace. It helps people explore 105 seeded public-scheme records, check likely eligibility with deterministic rules, prepare documents, track reminders and run local business tools. AI features prefer local Ollama and fall back to deterministic logic. Final decisions remain with the responsible government authority.

## Three-minute local demonstration

1. **Landing and navigation:** Open `http://localhost:3060` at desktop width. Point out the top-left Dashboard switch beside the brand, the disclaimer, and the 768px/mobile layout without clipping. The public landing page uses the same restricted service-worker cache policy.
2. **Citizen sign-in and dashboard:** Choose the synthetic demo citizen. On Overview, show the top-left Home switch and grouped sidebar. In **Workspace profiles & layout**, create a profile such as "Student planner" with the Student preset, reload to show persistence, toggle a widget off/on to show saved layout, add/remove a quick link, and add/complete/delete a reminder.
3. **Contextual assistant:** Use the header **Copilot** link (visible at desktop XL width) to open chat with a prefilled page prompt. Ask "What is the annual support under PM-KISAN?" and point out the visible model label and expandable execution details. Explain Ollama local mode versus deterministic fallback.
4. **Citizen tools:** Open Schemes to inspect seeded records and sources, run the Eligibility Wizard, open Family Benefits/Journey, and show the fraud warning flow. Keep source counts honest: 105 catalog rows, with 88 source-review rows still pending and one synthetic example.
5. **Office and finance:** Open Office, evaluate a safe spreadsheet formula, export CSV, and open Finance & Utilities to show GST calculation. Open ERP to show inventory/POS and connected workspace data.
6. **Platform and deployment:** In Admin, show evaluation labs and the Platform services strip (version 6.0.0-rc2, provider name, storage backend). Show `/health` and `/api/health` parity. Explain that free-tier configuration is ready in `render.yaml`, `frontend/vercel.json` and `deployment/FREE_TIER_DEPLOYMENT.md`, and show the live homepage. Label any mocked model demonstration explicitly.

## Evidence to cite

- `evidence/v6/pytest.log`: backend 42 passed, 34 warnings; `evidence/v6/verify_janseva.log`: 37/37 browser checks; `verify_rc_switch.log`, `verify_v5.log`, `verify_v6.log`, `sw.log`, `contrast_audit.json`.
- `docs/V6_REQUIREMENTS.md` and `docs/V6_PROGRESS.json`: PASS/PARTIAL/OPEN/EXCLUDED rows and measured limits.
- `docs/V6_RECOVERY.md`: reproduction commands and release status.
- `deployment/FREE_TIER_DEPLOYMENT.md`: manual zero-cost deployment steps and caveats.

## Draft closing statement

The local v6 candidate demonstrates a customizable citizen dashboard, visible AI provider reporting, configurable storage, stronger production defaults and a preserved citizen-services suite. It is a release candidate, not a claim that all v6 scope is complete. External cloud deployment, government partner integrations, paid/hosted inference, native translation review, live quality assessment, native wrappers and official KALNYX rules remain open or blocked.

## RC2 recording insert

Use a disposable account. Show the density selector and reorder widgets, then reload. Save a harmless memory, export it and remove it. Map synthetic OCR fields, compare document versions and replay a read-only workflow. Show a pending approval stopping the trace, followed by explicit approval and continuation. Ask Copilot from the dashboard and point to the model label for the new answer. State whether fallback was used. End with 500 deterministic checks, 21 partial or dated source reviews across 105 records and the review backlog. Keep credentials, real identities, generated exports and unrelated tabs off camera. The proposed duration is an editorial choice.

## Public walkthrough

Open the live site and sign in with a disposable account. Search for National Career Service and show the no-fee source. Run a synthetic assessment and distinguish missing evidence from eligibility. Demonstrate the document workflow with a plain synthetic note. Show fallback honestly. Record hosted generation only after a successful post-deploy check. Close with workflow approval and the limits of advisory screening.

## Before any submission

Confirm the organiser's official track, deadline, allowed technologies, required video length, repository access, licensing and AI-use disclosure. Keep this draft private until reviewed. No submission, push or publication has been made.
