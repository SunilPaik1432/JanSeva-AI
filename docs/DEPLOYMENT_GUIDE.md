# JanSeva AI — Deployment Guide (Zero-Cost Local & Container Stack)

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
