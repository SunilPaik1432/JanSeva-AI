See the [v5 private draft](KALNYX_V5_DRAFT.md) for the current demonstration. The v4 material below is historical.

# KALNYX Build Challenge 2026 — Submission Pack (`KX-005`)

> **Official Rules Verification Status:** External search for official KALNYX Build Challenge 2026 portal rules, submission schema, and deadline (`KX-005`) returned no publicly indexed authoritative specification (`BLOCKED_SOURCE_VERIFICATION`). Verify official challenge guidelines manually on the submission portal before submitting. Auto-submission and unauthorized repository publication are disabled.

## Project Summary
- **Title:** JanSeva AI — Intelligent Citizen Assistance Ecosystem (Enterprise Edition v4.0.0)
- **Developer:** Sunil Paik
- **Budget:** INR 0 external spend
- **Catalog:** 43 curated schemes (42 verified `.gov.in` / `.nic.in` / `jansamarth.in` + 1 explicitly unverified governance demo), 44 source records, 28 States + 8 UTs directory.

## Verified v4.0.0 Proof Points
- **Backend Tests (`pytest`):** **23/23 passed** (including Hypothesis property tests & isolated backup/restore)
- **Static & Security Scans:** `ruff` **0 critical errors**, `bandit` **0 High issues** (1 benign SSRF deny-list check)
- **Frontend Checks:** ESLint **0 errors / 0 warnings**, TypeScript **0 errors**, Vitest **3/3 passed**, Next.js build **36/36 routes**
- **Playwright Live E2E + A11y + Multi-Viewport + PWA:** **37/37 passed** (`Ollama: True`)
- **Bounded Load & Mutation Suite:** 24 concurrent requests (`0` errors, `43 ms` median, `112 ms` p95); **3/3 targeted mutations killed**
- **Docker Compose + PostgreSQL 16:** Verified healthy, Alembic head `c4e91f02a8d1` (`76` public tables), restart persistence, and live `pg_dump` restore (`43` schemes)
- **Release Package:** `release/JanSeva-AI-v4.0.0.zip`

## Manual Placeholders Before Portal Upload
- **Repository Link:** `<PENDING_MANUAL_GITHUB_PUSH>`
- **Deployment Link:** `<PENDING_AUTHORIZED_HOST_OR_LOCAL_DEMO>`
- **Demo Video Link:** `<PENDING_MANUAL_SCREENCAST>`
