# JanSeva AI 6.0.0-rc2 requirement ledger

Inherited RC1 evidence remains scoped to its original run. New rows break out individual RC2 checks. Counts are not a completion percentage.

{"PASS":48,"PARTIAL":10,"BLOCKED":2,"OPEN":1,"MANUAL":2}

| ID | Requirement | Status | Evidence | Gap |
|---|---|---|---|---|
| V6-01 | Batch 1: top-left Dashboard switch and authenticated Home switch with preserved sidebar | PASS | scripts/verify_rc_switch.py: 16 guest checks plus login, dashboard, collapse, home, mobile switch, developer, admin denial and ERP persistence. | Chromium only. |
| V6-02 | Batch 1: 768px branding clipping and responsive header | PASS | verify_rc_switch.py viewport checks; verify_janseva.py 37/37 including 768x1024 tablet and 390x844 mobile zero overflow; contrast audit 16 viewport states with zero overflow. | Firefox and WebKit untested. |
| V6-03 | Batch 1: visible AI Chat model label without hidden-detail ambiguity | PASS | tests/e2e/verify_janseva.py waits for visible data-testid=model-used and expands its own execution details; 37/37 E2E passed. Frontend typecheck and lint passed. | Live model quality depends on installed Ollama models. |
| V6-04 | Batch 1: stale evidence/rc1/verify_v5.log workflow failure | PASS | tests/e2e/verify_v5.py rerun against fresh build: PASS mobile spreadsheet, export, claim warning and GST; exact formatted gross total is 1,180.00. | None for this scoped workflow. |
| V6-05 | Batch 1: health endpoint discovery and hosting probe alias | PASS | RC2 /api/health and /health, /ready checks database availability. | Hosted health not observed. |
| V6-06 | Batch 1: local Ollama connectivity after backend restart | PASS | Live PostgreSQL and Ollama connected. Fresh QA qwen2.5:3b stream. | Local only. |
| V6-07 | Batch 1: latest frontend build served | PASS | Docker frontend HTTP 200 and 38 static pages, RC2 footer observed. | None locally. |
| V6-08 | Batch 1: PWA cache isolation preserved | PASS | node --test tests/e2e/verify_sw.mjs: 3 passed, covering unrelated cache preservation, private/query/RSC/API bypass and public-only offline refresh. | Installed-client upgrade matrix remains limited. |
| V6-09 | v6 customizable dashboard profiles and widget layout | PASS | Alembic revision c7a6e5d4f3b2 creates dashboard_profiles; test_v6.py CRUD/activation/isolation passed; verify_v6.py browser create, activate, reload persistence, widget toggle persistence passed. | Density setting is stored/validated but not yet applied to visual layout. |
| V6-10 | v6 dashboard favorite quick links | PASS | dashboard_favorites table, /api/v6/dashboard/favorites routes, safe internal-href validation, owner isolation in test_v6.py; add/remove flow in verify_v6.py. | Fixed category/sort preset controls are minimal. |
| V6-11 | v6 citizen reminders | PASS | citizen_reminders table, /api/v6/reminders routes, due-date validation, overdue calculation, complete/delete and owner isolation in test_v6.py; browser add/complete/delete in verify_v6.py. | In-app storage only. EMAIL/BOTH channel labels do not send email; push delivery not implemented. |
| V6-12 | v6 universal contextual Copilot | PARTIAL | Page guidance for Documents, Dashboard, Eligibility and Schemes. Mocked hosted SSE with Documents context passed. | Live hosted quality and coverage across other pages remain open. |
| V6-13 | v6 provider-agnostic AI abstraction with zero-cost default | PASS | app/services/ai_providers.py supports ollama, openai_compatible and deterministic fallback; test_v6.py verifies status redaction, configured hosted adapter via mocked HTTP, missing-key failure and deterministic fallback. | A real hosted provider call was not made because no paid credentials were used. |
| V6-14 | v6 configurable user-scoped object storage | PARTIAL | Two live accounts. Owner downloads matched twice and second account received 404. | Restart durability and live S3 untested. |
| V6-15 | v6 Alembic revision 006 and PostgreSQL parity | PASS | PostgreSQL scratch 006 to 007, original volume restart and pg_dump/restore probe passed. See RC2_CHECKPOINT.md. | Full historical data equivalence was not measured. |
| V6-16 | v6 INR 0 deployment configuration | PASS | Render blueprint with /ready, deterministic provider, database storage and Vercel frontend config. | Deployment requires authorization. |
| V6-17 | v6 production security hardening | PASS | SESSION_COOKIE_SECURE wiring, HSTS in production/secure mode, Permissions-Policy, ENABLE_PUBLIC_DEMO gate, internal-only favorite/reminder href validation, auth/owner isolation tests; test_v6.py covers demo gate and HSTS. | Shared demo account remains writable when intentionally enabled; full Ruff debt is open. |
| V6-18 | Core citizen schemes, eligibility, saved schemes and application tracking | PASS | Historical v4/v5 tests and verify_janseva.py 37/37 cover catalog search, scheme sources, eligibility wizard, saved schemes, dashboard and reports. | Scheme details still require periodic official-source review. |
| V6-19 | 25-agent orchestration | PARTIAL | 25 unique capability names. OpenAPI resolves 24 API destinations. Chat page and voice control exist. MCP operation test ran every registered tool. | Endpoint coverage does not establish output quality for all responsibilities. Physical speech testing outstanding. |
| V6-20 | Visual workflow builder | PASS | Validated snapshot, replay, approval, continuation and cancellation in isolated API and Chromium runs. | Deadlines and cancellation are cooperative at step boundaries. Approval expiry checked on control. |
| V6-21 | Research, fact intelligence, memory, fraud and voice | PARTIAL | Opt-in disabled by default. Local profile eligibility, no raw profile in model prompt, cache and memory checks passed. | Voice permissions and claim quality remain open. |
| V6-22 | Citizen, family, life-event and readiness tools | PASS | verify_janseva.py passes Family Profiles and potential benefits, 10-stage Citizen Journey, All-India states/UTs directory, Knowledge Graph, citizen services, certificates and readiness score. | State-specific service details remain curated snapshots. |
| V6-23 | Government knowledge-base source verification | PARTIAL | 105 records including 22 field checked, 82 pending and one synthetic. See V5_SOURCE_REVIEW.tsv. | 21 partial reviews and one outdated window. Additional fields require review. |
| V6-24 | Agriculture workspace | PASS | test_v4.py and verify_janseva.py pass crop profit Decimal calculation, agriculture workspace rendering and related domain directories. | No v6-specific agriculture expansion. |
| V6-25 | Expanded ERP, CRM and finance intelligence, including personal finance | PARTIAL | Statement-to-cash-ledger matching with duplicate handling, date and owner isolation, bank/book difference, 30/60/90 day projections, ERP refund correction. | Read-only reconciliation. No bank sync, full double-entry posting or accountant signoff. |
| V6-26 | Document, OCR, PDF and office suite | PASS | Full backend suite plus verify_janseva.py pass OCR sample, PII redaction, PDF/bundle tools, DOCX export, safe spreadsheet formulas/CSV, text redaction and Office UI; verify_v5.py passes mobile spreadsheet and GST workflow. | Native DOCX/XLSX round-trip editing, layout-preserving scan redaction and full camera scanner workflow remain unsupported. |
| V6-27 | Career, education, public services, developer platform, admin and security | PASS | test_phase3.py, test_v5.py and verify_janseva.py pass career/RTI studio, public services, developer keys/webhooks, admin console, 2FA/security/privacy export, metrics and admin eval labs. | External partner integrations and real webhook delivery to third parties are untested. |
| V6-28 | 23-locale localization and accessibility | PARTIAL | 23 dictionaries with 81 explicit keys each. RTL ur, ks, sd. 3 Vitest passes. | Hardcoded page text remains. Native and screen reader review required. |
| V6-29 | PWA and cross-platform wrappers | PARTIAL | PWA manifest, service worker registration, offline fallback and 3/3 Node cache-policy tests pass. | No native Android/iOS/desktop wrapper packages or app-store builds were added. |
| V6-30 | Expanded deterministic evaluation toward 500 cases | PASS | Combined 500 deterministic cases passed with non-admin denial, test_v6_rc2.py. | Does not measure live model quality. |
| V6-31 | Reliability and observability | PARTIAL | Health endpoints, X-Correlation-ID headers, structured audit/observability endpoints, metrics, deferred jobs and worker recovery tests pass in the 42-test suite. | No automated backup restore drill, external uptime monitoring or multiworker lease stress test in v6. |
| V6-32 | Security acceptance | PARTIAL | 23 direct and 64 transitive Python package versions checked against PyPI. Old local Docker images flagged 3 critical and 44 high findings. | Candidate frontend 0 critical/high. Backend security-rc has 2 critical and 9 high with no fixed version listed. See TEST_REPORT.md. |
| V6-33 | Requirement ledger, progress and recovery documentation | PASS | docs/V6_REQUIREMENTS.md, docs/V6_REQUIREMENTS.json, docs/V6_PROGRESS.json, docs/V6_RECOVERY.md; historical master/v5 matrices preserved. | None. |
| V6-34 | KALNYX draft and demo guide | PASS | docs/KALNYX_V6_DRAFT.md describes a local synthetic demo and evidence pointers; no submission or publication performed. | Official KALNYX challenge track, deadline and upload schema remain unconfirmed. |
| V6-35 | Public online deployment and live URL | PASS | Public homepage and Render readiness returned HTTP 200. Registration, login, dashboard, schemes and evaluation succeeded. | Hosted chat correction awaits deployment. |
| V6-36 | External government integrations (DigiLocker, UMANG, API Setu, BHASHINI, e-Sign) | BLOCKED | No authorized credentials or onboarding available; no fake integrations added. | Requires institutional credentials and official API approval. |
| V6-37 | Cross-browser, physical microphone and dual-model residency | OPEN | Chromium tests passed; physical mic and Firefox/WebKit were not runnable; Ollama local models verified installed but not simultaneously benchmarked in v6. | Manual browser/microphone testing and >8GB RAM benchmark remain open. |
| V6-38 | External spend INR 0 | PASS | No paid service, credential, cloud resource, package or submission was purchased or created; local Ollama and deterministic fallback used. | Optional hosted AI or S3 may cost money if an operator configures them later. |
| V6-39 | Approval gate stops following nodes | PASS | test_v6_rc2.py trace assertion |  |
| V6-40 | Workflow cancellation during execution | PASS | test_cancel_between_running_steps and browser replay cancellation passed. | In-flight calls may complete before cancellation takes effect. |
| V6-41 | Workflow deadline enforcement | PASS | Per-run absolute deadline stored in output JSON. Expired approval continuation test passed. | No hard interruption inside a blocking tool. |
| V6-42 | Production host rejection | PASS | test_rc2_production.py |  |
| V6-43 | Production seed without user accounts | PASS | test_rc2_production.py |  |
| V6-44 | Readiness returns safe 503 on DB fault | PASS | test_rc2_production.py |  |
| V6-45 | Document version restore isolation | PASS | test_v6_rc2.py |  |
| V6-46 | Editable OCR field mapping | PASS | test_v6_rc2.py and browser |  |
| V6-47 | Memory export and deletion | PASS | test_v6_rc2.py |  |
| V6-48 | Dashboard order persistence | PASS | verify_v6_rc2.py |  |
| V6-49 | Dashboard density reload | PASS | Isolated Chromium compact layout persisted across reload. |  |
| V6-50 | PostgreSQL binding restricted to loopback | PASS | docker port 127.0.0.1:5433 |  |
| V6-51 | Physical device installation | MANUAL | Not accepted | Check iOS and Android |
| V6-52 | Native review of translations | MANUAL | Not accepted | Review all languages, especially low-resource drafts |
| V6-53 | Hosted restart persistence | BLOCKED | Repeated reads passed during normal operation. | Requires a controlled restart and retrieval of a pre-restart synthetic object. |
| V6-54 | Active chat reply model label | PASS | Fresh conversation qwen2.5:3b in evidence/rc2-copilot.log |  |
| V6-55 | Sindhi right-to-left layout direction | PASS | i18n.test.ts |  |
| V6-56 | Extension popup in Chromium | PASS | Unpacked Chromium extension popup returned MUDRA results from local backend. | Chromium only. |
| V6-57 | Approval continuation on the saved graph | PASS | Approved gate continued once. A new replay paused for its own decision. | Scoped to local checks. |
| V6-58 | Chat profile minimization | PASS | Prompt assertions and fresh opt-out Chromium stream. | Scoped to local checks. |
| V6-59 | All 51 registered MCP operations | PASS | test_stdio_operations exercised registered tools with synthetic data and invalid requests. | Scoped to local checks. |
| V6-60 | Cash reconciliation isolation | PASS | test_statement_reconciliation and browser comparison. | Scoped to local checks. |
| V6-61 | Cash scenario calculations | PASS | Paise-based cash balances, daily average projection and refund regression. | Scoped to local checks. |
| V6-62 | Render and Vercel file defaults | PASS | scripts/check_rc2_deployment.py passed locally. | Scoped to local checks. |
| V6-63 | Production npm advisories | PASS | npm audit --omit=dev reported zero after updating PostCSS. | Scoped to local checks. |
