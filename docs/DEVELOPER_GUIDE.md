# JanSeva AI — Developer & API Guide (v3.0.0)

## Local Startup (Windows PowerShell)
```powershell
Set-Location 'D:\Sunil-Resume-Projects\JanSeva-AI'
.\scripts\start.ps1
```
- Backend FastAPI + Swagger: `http://localhost:8060/docs`
- Prometheus Metrics: `http://localhost:8060/api/metrics`
- Versioned Read APIs: `/api/v1/health`, `/api/v1/schemes`, `/api/v1/citizen-services`, `/api/v1/states-directory`, `/api/v1/knowledge-graph`

## SDKs
- **Python SDK:** [`sdk/python/janseva_sdk.py`](file:///D:/Sunil-Resume-Projects/JanSeva-AI/sdk/python/janseva_sdk.py)
- **TypeScript SDK:** [`sdk/typescript/src/index.ts`](file:///D:/Sunil-Resume-Projects/JanSeva-AI/sdk/typescript/src/index.ts)

## Standalone MCP Server (Stdio)
Run from `backend/`:
```powershell
.\.venv\Scripts\python.exe -m app.tools.mcp_stdio_server
```
Exposes `search_schemes`, `get_scheme_details`, `get_scheme_sources`, `evaluate_eligibility`, and `analyze_suspicious_message`.

## Database Migrations
Startup calls `ensure_database_migrated()` (`app/db/migrations.py`), executing `alembic upgrade head` automatically before seeding, across both SQLite and PostgreSQL 16 without requiring manual stamps.
