# JanSeva AI 6.0.0 cloud candidate

[Live site](https://jan-seva-ai-theta.vercel.app) · [Source](https://github.com/SunilPaik1432/JanSeva-AI)

The live baseline uses deterministic fallback. This local candidate routes consenting chat turns through the configured provider. It omits history, private tools and profile data from hosted requests. Hosted generation is buffered for redaction before SSE delivery. Live inference and restart persistence remain unverified.

See [installation and rollout](docs/DEPLOYMENT_GUIDE.md) and [test evidence](TEST_REPORT.md).

See [v6 verification and recovery](docs/V6_RECOVERY.md), [v6 requirement ledger](docs/V6_REQUIREMENTS.md), [v6 progress](docs/V6_PROGRESS.json), [zero-cost deployment configuration](deployment/FREE_TIER_DEPLOYMENT.md) and [private KALNYX draft](docs/KALNYX_V6_DRAFT.md). Historical v5 records remain in [v5 recovery](docs/V5_RECOVERY.md) and [source review](docs/V5_SOURCE_REVIEW.tsv). Earlier release figures below describe the v4 baseline.

> **Disclaimer:** JanSeva AI is an independent informational platform, not an official Government of India service. Final eligibility and approvals are determined by the respective government authorities. External development budget: **INR 0**.

## Key Capabilities (Enterprise Edition v4.0.0)
- **Curated Knowledge Base (43 Schemes) & All-India Coverage:** 42 verified `.gov.in` / `.nic.in` schemes + 1 explicit unverified demo across MSME, Agriculture, Solar, Education, Employment, Health, Housing, Welfare, Disability (`UDID`), e-Shram, Ujjwala, and SVAMITVA (`44` official sources, `28` States + `8` Union Territories directory, Knowledge Graph).
- **Citizen Domain Workspaces (`/agriculture`, `/finance-utilities`, `/public-services`, `/services`):** Crop Surplus ROI (`Decimal` precision), CSV Bank Statement Categorizer, Housing Rent-vs-Buy, PM Surya Ghar Solar Payback, NDMA SACHET alerts, Citizen Services & Compliance calendars.
- **Connected Small-Business ERP (`/erp`):** Inventory SKUs, Atomic POS sales/purchases & stock validation, supplier/customer party balances, payroll, SLM/WDV asset depreciation, and business Kanban tasks.
- **AI Studio Pro, Office Safety & 100-Case Eval (`/chat`, `/ai-studio`, `/pdf-tools`, `/admin`):** LangGraph orchestration, Multi-Model Router (`qwen2.5:3b` warm default, `qwen3:4b` with `think=False` fix), Hybrid RAG + GraphRAG, Word `.docx` & formula-safe `.csv` exports, QR/shortener safety inspector, read-only NL analytics, and 100-Case Eval Lab (`100/100`).
- **Enterprise Design System & 23 Locales:** Custom token theme (`light`/`dark`), `Ctrl+K` Command Palette, skip-link & WCAG landmarks, 22 Scheduled Indian Languages + English (with `ur`/`ks` RTL), offline PWA Service Worker (`sw.js`), JanSeva CLI (`sdk/cli/janseva_cli.py`), and Manifest v3 browser helper (`extensions/browser-helper/`).

## Quick Start (Windows PowerShell)
```powershell
Set-Location 'D:\Sunil-Resume-Projects\JanSeva-AI'
.\scripts\start.ps1
```
- **Frontend:** `http://localhost:3060`
- **API & Swagger Docs:** `http://localhost:8060/docs`
- **Stop Servers:** `.\scripts\stop.ps1`

See [`TEST_REPORT.md`](file:///D:/Sunil-Resume-Projects/JanSeva-AI/TEST_REPORT.md), [`docs/MASTER_REQUIREMENTS_MATRIX.md`](file:///D:/Sunil-Resume-Projects/JanSeva-AI/docs/MASTER_REQUIREMENTS_MATRIX.md), [`docs/PERFORMANCE_REPORT.md`](file:///D:/Sunil-Resume-Projects/JanSeva-AI/docs/PERFORMANCE_REPORT.md), and [`ARCHITECTURE.md`](file:///D:/Sunil-Resume-Projects/JanSeva-AI/ARCHITECTURE.md).
