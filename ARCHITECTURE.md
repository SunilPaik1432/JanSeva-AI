# JanSeva AI — System Architecture (v4.0.0)

```
Next.js 15 / React 19 / TypeScript Frontend (:3060) — Design Tokens + Ctrl+K Command Palette + 23 Locales (LTR & ur/ks RTL)
  ├── Public & Domain Suites: /, /schemes, /schemes/[slug], /eligibility, /loans, /fraud, /offices, /states (28+8),
  │                           /knowledge-graph, /services, /agriculture, /finance-utilities, /public-services, /simplified
  ├── Citizen, ERP & AI Workspaces: /dashboard, /erp (Inventory/POS/HR/Assets/Kanban), /chat (SSE streaming), /ai-studio,
  │                                 /research, /workspace-tools, /career, /business, /documents, /pdf-tools (DOCX/CSV/Diff),
  │                                 /journey, /calendar, /applications, /reports, /benefits
  ├── Security & Dev: /settings, /security (TOTP 2FA, API Keys, Webhooks, Privacy Export)
  ├── Admin & Observatory: /admin (Sources, Replay, 12/50/100-Case Eval Labs, Backups, Feature Flags)
  └── Companion Tools: sdk/cli/janseva_cli.py, sdk/python, sdk/typescript, extensions/browser-helper (MV3)
        │  REST JSON + SSE Streaming + Offline PWA (sw.js v4)
        ▼
FastAPI Backend (:8060) — Middleware: Security Headers + X-Correlation-ID + Prometheus /api/metrics
  ├── Alembic First-Boot Engine (app/db/migrations.py) -> Revisions 9d2a94d23b05 -> a8b3c1e74f12 -> c4e91f02a8d1 (76 PG Tables)
  ├── Security Layer: PBKDF2-SHA256, JWT/Cookies, RBAC, HTTP 429 Rate Limiter, SSRF Guard, PII Redaction, Formula-Safe CSV, NL SQL Allowlist
  ├── AI & Knowledge Layer: MultiModelRouter (qwen2.5:3b warm / qwen3:4b think=False), SemanticResponseCache, LangGraph, Hybrid RAG + GraphRAG, MCP Stdio
  ├── Domain & ERP Engines: Eligibility (43 Schemes), V4 Domains (Agri/Finance/Solar/Public), Connected ERP (Atomic POS/Stock), Business Suite, Tesseract OCR
  └── Dual Persistence: SQLite (WAL) / Docker PostgreSQL 16 (janseva-ai-stack) + Nginx (deployment/nginx.conf)
```

## Architecture Decision Records (`PART 116`)
1. **Warm `qwen2.5:3b` Default & `qwen3:4b` `think=False` Fix:** Because host has ~4.16 GB free RAM, hot-swapping 1.9 GB + 2.5 GB models caused cold spikes, and `qwen3` hidden thinking exhausted `num_predict`. Decision: default to warm `qwen2.5:3b`, suppress `qwen3` thinking tokens under bounded requests, preserve deterministic fallback.
2. **Deterministic Eligibility & Decimal Financial Engines:** Eligibility and financial math (EMI, crop profit, ERP POS, depreciation) never delegate calculations to an LLM, preventing hallucinated approvals or float drift.
3. **Auth Token Preservation Across Offline PWA Reloads:** `AppContext.tsx` clears `janseva_token` only on HTTP `401`/`403`, never on offline network errors, preserving citizen continuity across Service Worker fallback transitions.
4. **Password-Safe Alembic Lifespan Boot:** `migrations.py` passes `url.render_as_string(hide_password=False)` instead of `str(url)` so Docker PostgreSQL migrations execute cleanly without password masking.
