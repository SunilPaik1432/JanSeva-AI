# Changelog

## [4.0.1] — 2026-12-17 (Critical UI/UX Design System & Contrast Correction)
### Fixed & Improved
- **Hero Contrast & Layering Fix (`globals.css`, `page.tsx`):** Replaced `.hero-grid-pattern` (`background-image` override) with `.hero-surface` combining `#0b1e36` fallback with layered radial grid + navy-to-teal linear gradient, raising hero H1 contrast from `1.07:1` to `> 14:1` and `Platform Guarantees` card readability in light and dark themes.
- **Full Tailwind Scale & Enterprise Semantic Tokens (`tailwind.config.ts`, `tokens.css`, `globals.css`):** Restored full `teal` and `saffron` color scales alongside `navy` `50..950`, raised muted (`#475569`), secondary (`#334155`), emerald (`#047857`), and rose (`#be123c`) contrast across both Light and Dark themes, fixed Windows native `<select>/<option>` dark contrast, and refined `simplified/page.tsx` high-contrast cards.
- **Enterprise Component Library & Shell (`EnterpriseUI.tsx`, `AppShell.tsx`, `CommandPalette.tsx`):** Added standardized `Button` (`primary`, `secondary`, `teal`, `ghost`, `danger`) and `Card` (`default`, `elevated`, `muted`) variants, active sidebar border indicator, compact mobile language selector preventing brand truncation (`360px`/`390px`), and `Escape` close support on Command Palette.
- **Visual & Contrast Verification:** Passed `16/16` multi-viewport checks (`360x800` to `1920x1080` in Light & Dark) and `65/65` route-mode DOM contrast checks (`0` contrast violations, `0` horizontal overflows), plus `37/37` Playwright E2E regression tests.
- **Process Cleanup (`scripts/stop.ps1`):** Added automatic cleanup of stale orphaned JanSeva processes on `8060`/`3060`.

## [4.0.0] — 2026-12-17 (Enterprise Edition & Full Verification)
### Added & Fixed
- **Live PostgreSQL 16 + Docker Compose Fix & Verification:** Fixed password masking (`str(engine.url)` -> `render_as_string(hide_password=False)`) in `app/db/migrations.py`; verified full `janseva-ai-stack` build & startup (`janseva-postgres`, `janseva-backend`, `janseva-frontend`), Alembic head `c4e91f02a8d1` (`76` public tables), container restart persistence, live `pg_dump` restore (`43` schemes), and Host Ollama connectivity via `host.docker.internal:11434`.
- **Qwen3 Diagnostic & Security Hardening:** Added `"think": False` for `qwen3*` in `ollama_client.py` after measuring hidden thinking token exhaustion (`13.06s`, empty content); upgraded `orchestrator.py` cache digest from MD5 to SHA-256 (`0` Bandit High findings); fixed `document_tools.py` `Optional` import and `business_suite.py` extreme micro-rate zero-division guard caught by Hypothesis fuzzing.
- **Knowledge Catalog Expansion (43 Schemes, 44 Sources):** Added 9 verified `.gov.in`/`.nic.in` schemes (`e-Shram`, `PM Ujjwala`, `PM-KUSUM`, `Soil Health Card`, `Startup India Seed Fund`, `SVAMITVA`, `IGNOAPS`, `IGNWPS`, `UDID`).
- **New Enterprise Domains (`/agriculture`, `/finance-utilities`, `/erp`, `/public-services`):** Agriculture crop surplus profit (`Decimal`), CSV bank statement categorizer, Housing rent-vs-buy, PM Surya Ghar solar payback, NDMA SACHET/welfare/compliance directories, Connected Business ERP (SKU inventory, atomic POS sales/purchases/reversals, parties, payroll, SLM/WDV asset depreciation, Kanban tasks).
- **Office, GraphRAG, 100-Case Eval & CLI/Extension:** Added `python-docx` DOCX export, formula-safe CSV export, QR/shortener link safety checker, read-only allowlisted NL analytics, GraphRAG neighborhood builder, 100-Case Eval Lab (`100/100`), `sdk/cli/janseva_cli.py`, and `extensions/browser-helper` (Manifest v3).
- **Enterprise Design System & 23 Languages:** Added `tokens.css`, `EnterpriseUI.tsx`, `CommandPalette.tsx` (`Ctrl+K`), breadcrumbs, skip-link, offline auth-token persistence fix (`api.ts` + `AppContext.tsx`), and 22 Scheduled Indian Languages + English with `ur`/`ks` RTL directionality.

## 2026-12-17 · Unreleased cloud candidate

Added per-turn hosted consent, configured model routing, safe Markdown, session guards, OCR language packages and archive completeness checks.
