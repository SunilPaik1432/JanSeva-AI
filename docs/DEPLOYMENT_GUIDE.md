# JanSeva AI — Deployment Guide (Zero-Cost Local & Container Stack)

## Existing cloud rollout · 2026-12-17

[Live site](https://jan-seva-ai-theta.vercel.app) · [Source](https://github.com/SunilPaik1432/JanSeva-AI)

The live baseline uses deterministic fallback. This local candidate routes consenting chat turns through the configured provider. It omits history, private tools and profile data from hosted requests. Hosted generation is buffered for redaction before SSE delivery. Live inference and restart persistence remain unverified.

Keep the existing projects and URLs. The steps below for initial provisioning apply only to fresh installations. After approval, review the exact diff, commit only candidate files and push main. Verify the Vercel build and use Render Manual Deploy for that same SHA. Keep automatic Render deployment disabled. Check /ready, log in with synthetic data, enable external AI for one public question, and verify model metadata and citations in normal and streaming chat. Repeat without consent and expect fallback. Check an existing synthetic download across the deployment. Roll back to the last working deployment if readiness fails.

Google lists a December 1, 2026 shutdown for gemini-2.5-flash and describes replacement routing. Check free access and quota privately before any hosted request. Do not enable billing. See https://ai.google.dev/gemini-api/docs/deprecations.


## 1. Native Development / Local Deployment (INR 0)
- Prerequisites: Python 3.12+/3.14, Node 20+, local Ollama (`qwen2.5:3b`, `qwen3:4b`, `nomic-embed-text:latest`), optional Tesseract OCR + `eng/hin/mar` traineddata.
- Start cleanly with `.\scripts\start.ps1` and stop with `.\scripts\stop.ps1`.

## 2. Isolated Docker Compose Stack (PostgreSQL 16 + FastAPI + Next.js)
```powershell
Set-Location 'D:\Sunil-Resume-Projects\JanSeva-AI'
docker compose -p janseva-ai-stack up -d --build
```
- Uses isolated project name `-p janseva-ai-stack` so unrelated containers remain untouched.
- Maps PostgreSQL on `127.0.0.1:5433`, Backend on `:8060`, Frontend on `:3060`.
- `backend` automatically runs `alembic upgrade head` on fresh PostgreSQL 16 via `ensure_database_migrated()`, followed by idempotent `seed_database()`.
- Reference Nginx configuration template is provided in [`deployment/nginx.conf`](file:///D:/Sunil-Resume-Projects/JanSeva-AI/deployment/nginx.conf). Never expose Ollama (`:11434`) directly to the public internet.
