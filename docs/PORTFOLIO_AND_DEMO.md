# JanSeva AI — Portfolio Material & Demo Walkthrough Guide

## GitHub Description
Independent full-stack agentic AI citizen-services platform for Indian government scheme discovery, deterministic eligibility screening, MSME financial planning, safe local document OCR/redaction, and fraud awareness (Next.js 15, FastAPI, LangGraph, MCP, Ollama, PostgreSQL/SQLite).

## Concise Product Overview
JanSeva AI helps Indian citizens—students, farmers, artisans, MSME entrepreneurs, and job seekers—navigate central and state public programmes without risking sensitive identifiers or relying on opaque AI guesses. Deterministic rule evaluation and verifiable `.gov.in` citations are separated from local LLM synthesis (`qwen2.5:3b` / `qwen3:4b` via Ollama), with full deterministic fallback when inference is offline.

## Technical Architecture Summary
- **Frontend**: Next.js 15 App Router, React 19, TypeScript, Tailwind CSS, PWA (`manifest.ts`, `sw.js`), English/Hindi/Marathi i18n, Accessibility Center, Simplified Citizen Mode.
- **Backend**: FastAPI + SQLAlchemy 2 + Alembic (SQLite & PostgreSQL 16), PBKDF2-SHA256 + JWT/HttpOnly auth, RBAC, sliding-window rate limiter, SSRF-protected official URL fetcher.
- **Agentic & Tool Layer**: 4-node LangGraph `StateGraph` (`route` -> `retrieve_and_tools` -> `synthesize` -> `safety`), Hybrid RAG (`nomic-embed-text` + keyword scoring), standalone MCP stdio server (`MCPServer`), ReportLab PDF & ZIP bundle generators, Tesseract OCR (`eng`, `hin`, `mar`) + Fernet vault encryption.

## Resume-Ready Bullet Points (Grounded in Verified Features)
- Built **JanSeva AI**, a full-stack citizen-services and MSME planning platform (Next.js 15, FastAPI, SQLAlchemy, PostgreSQL/SQLite) featuring 24 curated government scheme records, deterministic rule-based eligibility screening, and traceable `.gov.in` source governance.
- Engineered a bounded **LangGraph** multi-workflow assistant with hybrid RAG (`nomic-embed-text`), local **Ollama** inference (`qwen2.5:3b`, `qwen3:4b`), deterministic fallback, and a standalone **MCP stdio** tool server verified via `ClientSession` handshake and schema tests.
- Implemented privacy-preserving document intelligence using local **Tesseract OCR** (`eng`, `hin`, `mar`), `pypdf` utilities, Fernet encryption at rest, and automated regex redaction of 12-digit IDs and PAN patterns.
- Built an **MSME Business Studio** with deterministic EMI, working capital, break-even, cash-flow, verified subsidy calculators, and a 20-section PDF project report builder, alongside an Admin Evaluation Lab and Agent Observatory.

## Technical Interview Discussion Guide
1. **Why separate deterministic eligibility from LLM generation?** LLMs can hallucinate thresholds or imply guaranteed approval. Separating rule evaluation (`equals`, `greater_than_or_equal`, `in`, explicit `unverified` exclusion) ensures unknown attributes never become `LIKELY_ELIGIBLE`.
2. **How is SSRF prevented in Live Official Research?** Outbound fetches check scheme (`http`/`https`), host allowlists (`.gov.in`, `.nic.in`, `jansamarth.in`, etc.), DNS-resolved IP ranges (blocking private/loopback/link-local/metadata IPs), redirect targets, and response byte caps (`512 KB`).
3. **How does PWA caching avoid leaking private data?** `sw.js` caches only public routes (`/`, `/schemes`, `/eligibility`, `/loans`, `/fraud`, `/offices`) and explicitly bypasses `/api/*` and authenticated routes.

## 14-Step Demo Walkthrough Script (3-5 Minutes)
1. **Landing Page**: Show independent platform disclaimer, multilingual switcher (`en`/`hi`/`mr`), and quick scheme search.
2. **One-Click Demo Citizen**: Enter synthetic demo account (`demo.citizen@janseva.example.org`) -> Dashboard real DB metrics.
3. **Scheme Explorer & Sources**: Search `MUDRA`, inspect `PM MUDRA Yojana` details & traceable `.gov.in` sources, compare schemes, and view the explicitly `UNVERIFIED` example record.
4. **Eligibility Wizard**: Complete 3-step profile -> inspect deterministic `LIKELY_ELIGIBLE` / `POTENTIALLY_ELIGIBLE` / `NOT_MATCHED` breakdown and download PDF summary.
5. **AI Chat Workspace**: Ask a scheme question -> show local Ollama response, grounded citations panel, tool execution badge, and Read Aloud / Voice Input controls.
6. **Document Center & PDF Tools**: Upload synthetic sample -> show automatic `[REDACTED_ID_12]` & `[REDACTED_TAX_ID]` masking, encrypted storage, and ZIP bundle export.
7. **Business Studio**: Run Working Capital / Break-Even calculator -> generate 20-section Business Project Report PDF.
8. **Citizen Journey & Calendar**: Show 10-stage journey tracker and `.ics` reminder export.
9. **Fraud Awareness**: Test scam message with advance fee + OTP + lookalike domain -> show deterministic warning indicators.
10. **Admin Console & Observatory**: Sign in as Admin -> run 12-case AI Evaluation Suite, review source versions, and view `AgentRun` traces.
