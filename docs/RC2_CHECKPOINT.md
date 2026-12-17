# 6.0.0-rc2 · 2026-12-17

## 2026-12-17 RC2 final local checkpoint

Base 559cbcc. Candidate only. No external deployment or spending. Keep old archives. [GitHub preparation](GITHUB_RELEASE.md) and [deployment guide](../deployment/FREE_TIER_DEPLOYMENT.md).

- WorkflowRun output_json stores the immutable validated graph and deadline without a schema change. POST /api/v6/workflow-runs/{id}/control?action=cancel or resume. Decide once in Human Approvals and resume from history. A legacy paused run needs replay. Deadlines are cooperative and waiting runs update at next control. Tests include cancellation from another request between nodes.
- Orchestrator no longer includes raw profile in model prompts. Opt-in disabled by default, local eligibility only, personal cache bypass, history-off generic titles. Earlier saved chat content remains untouched. Live reply with unchecked personalization showed generic scheme guidance. Review relevance and residual sensitive content before public use.
- Business Insights compares signed statement rows with scoped revenue and expense entries. Cash scenarios use historic daily averages. Ambiguous matches require manual review. No statement persistence. ERP refunds now count as outflow. Translation key reuse in chat and office. PostCSS override cleared production npm advisories. Four additional partial source reviews.
- Local evidence final-integration.log initially 51 passed, one test lookup error fixed via OpenAPI, two evaluation tests deselected. final-agents.log and final-cancel.log one pass each. Prior 500 deterministic result inherited. TypeScript, targeted lint, CI Ruff, Bandit, production build 38 pages, 225 OpenAPI paths. rc2-final-checks.log passed density, bank comparison, approval continuation, replay cancellation and Qwen stream. final-deploy.log passed manifests and real extension popup. QA container removed. No repeated PostgreSQL drills.
- Changes in backend/app agents, schemas, api and services, backend/tests/test_v6_rc2.py, frontend package lock and chat/office/business/ai-studio pages, tests/e2e/verify_v6_rc2.py, scripts and canonical ledgers. Archive via scripts/package-rc2.ps1 -Candidate rc2-final.

Next: Verify remaining official evidence, localization in context and hosted account/storage isolation before general release. Check V6_REQUIREMENTS.json for the remaining scoped gaps. Older handoff below is historical.


A · docker-compose.yml, scripts/check-rc2-pg.ps1. Live head f3b1c8d2e904, seven 006/007 tables with PK/FK, unique constraints on profiles, stored objects, memories, runs and versions. Scratch upgrade c7a6e5d4f3b2 → head, pg_dump/restore. Compose hit transient port conflict. Started replacement on original volume, verified 726 and head in both synthetic databases and removed both. Live users count 2 after restart. Before/after live counts comparison interrupted. Localhost 5433. Health 200, Ollama model discovery OK. Next verify gate stop and evaluation.

B-G partial. v6_ai_services.py stops at pending approval, test_v6_rc2.py asserts no downstream execution. 51 backend passes including combined 500 deterministic. Production seed/main/config/routes_auth/render.yaml hardened, test_rc2_production.py 1 pass. CI Ruff and Bandit exit 0. sw.js upgrade and anonymous precache, 3 Node passes. i18n.ts and test cover 23 x 81 draft strings incl Sindhi RTL. V5_SOURCE_REVIEW.tsv PMEGP partial. Pending frontend/build/browser, other product gaps and release accounting. Next inspect evidence/rc2-build.log.

H-I: frontend chat, AI Studio, AppShell, extension, browser scripts, ledger, deployment notes and packaging.
## RC2 local handoff 2026-12-17

See RC2_CHECKPOINT.md and V6_REQUIREMENTS.json for scope. External spend INR 0. No publication. Local Docker project janseva-ai-stack, frontend 3060, API 8060, PostgreSQL loopback 5433. Never recreate the volume. Live head f3b1c8d2e904.

Backend 51 tests then focused production startup 1. CI Ruff and Bandit clean. TypeScript, lint, Vitest 3, service worker 3, production 38 pages. Isolated Chromium RC2 workflow passed. Before final chat patch 16 viewport states and 69 route/theme pairs had no issues. Removed workflow ID zero fetch, fixed footer, chat scrolling and model label. First chat check matched seeded history. After frontend rebuild, focused fresh Copilot confirmed qwen2.5:3b at 7247 ms. Output repeated opted-in synthetic profile fields. Minimize profile disclosure before public use. No actual live quality score. Logs under evidence/rc2-* are local only. Prior 37-browser suite, all 51 MCP operations and all 25 responsibilities were not independently rerun. No external scans or live S3. RC2 source archive only.

Next: Add workflow cancellation and deadline state to WorkflowRun, check boundaries between steps and test that pending approval cannot be skipped by replay. Then verify private data removal, remaining product and banking gaps, translations in context and official sources. Use scripts/rc2-browser.ps1 with Docker and isolated QA. Read its logs for failures. Do not run scripts/check-rc2-pg.ps1 during active work because it restarts PostgreSQL.

## Cloud candidate verification, 2026-12-17

Base 6197ef4 remains live. Local changes await approval. INR 0.

- Integration with MCP and the combined 500-case evaluation excluded yielded 54 passes and one OCR failure. After adding Hindi and Marathi Tesseract data to the test environment, OCR and two hosted regressions passed. Total unique passing tests 55. Three catalog and eligibility checks passed again after narrowing NCS evidence. Ruff E9/F63/F7/F82 passed.
- Mocked OpenAI-compatible completion through both chat endpoints with Ollama off, including Documents context, returned the served model. Tested consent blocking, profile exclusion, timeout and HTTP 429. Hosted responses are buffered. No live provider success claimed.
- TypeScript and Markdown rendering smoke passed, including escaped HTML and blocked javascript links. Production Next.js build completed 37/37 static generation steps. Backend Docker import and English, Hindi and Marathi OCR language discovery passed. Images predate the NCS metadata edit.
- Public homepage and /ready returned 200. Chromium at 375 x 812 showed no horizontal overflow and one service worker. Two synthetic accounts registered and logged in with Secure HttpOnly cookies. Dashboard, schemes and assessment returned 200. Both baseline chat requests used fallback. A synthetic stored text file matched twice, and another account received 404. Logout succeeded and dashboard returned 401 without bearer credentials. No restart or offline durability claim.
- PyPI version advisory checks found no active advisories for 23 direct and 64 transitive local packages. Docker Scout critical/high counts on existing local images were backend 2/10 and frontend 1/34. Revised frontend 0/0 after excluding npm from runtime. Revised backend 2/15 including Debian Perl CVE-2026-151128 and CVE-2026-151129 with no fix listed by Scout. Resolve or assess exposure before deployment. These are local images, not a scan of Render.
- Source review covers 22 records at field level, with 82 pending and one synthetic. https://ncs.gov.in/ supports no fees. Age not established. https://www.pib.gov.in/PressReleasePage.aspx?PRID=1917668 confirms the original MSSC window ended 31 March 2025. Existing production records were not edited.
- Pending live hosted validation, controlled restart, full multilingual and RTL review, screenshot workflow, physical devices and microphone, multiworker stress, external integrations and output quality across all 25 destinations. See V6_REQUIREMENTS.json for scope. Local logs under release are excluded from distribution.
