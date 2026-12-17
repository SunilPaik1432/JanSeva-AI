# JanSeva AI v4.0.0 — Acceptance Criteria Contract

Every requirement in `docs/MASTER_REQUIREMENTS_MATRIX.md` is verified against the 14-point Completion Contract (`PART 05`):
1. Real backend/frontend/calculation logic exists (no placeholder views).
2. Input validation (Pydantic schemas / explicit bounds) & structured error handling exist.
3. Persistent database state (SQLAlchemy + Alembic DDL across SQLite & PostgreSQL) exists where required.
4. Strict authentication, RBAC, and per-user ownership isolation are enforced & tested.
5. Security boundaries (SSRF blocking, PII redaction, HTTP 429 limits, SQL query allowlist/formula-injection defense) are tested.
6. Official government facts rely exclusively on verified `.gov.in` / `.nic.in` sources, labeling unknowns cleanly.
7. Docker Compose runtime (`janseva-ai-stack`), Postgres migration, and backup/restore tests execute sequentially and pass on live containers.
