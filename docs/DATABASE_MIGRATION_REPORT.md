# JanSeva AI v4.0.0 — Database Migration & Persistence Report

## Schema & Alembic Revision Chain
- **Migration Runner:** [`backend/app/db/migrations.py`](file:///D:/Sunil-Resume-Projects/JanSeva-AI/backend/app/db/migrations.py) runs `alembic upgrade head` automatically during FastAPI lifespan startup (`ensure_database_migrated()`), using `url.render_as_string(hide_password=False)` so PostgreSQL passwords are never masked during Alembic migration execution.
- **Revisions:** `9d2a94d23b05` (Phase 1–2 baseline) -> `a8b3c1e74f12` (Phase 3 ecosystem) -> `c4e91f02a8d1` (`003_v4_enterprise.py`, adding `erp_products`, `erp_parties`, `erp_transactions`, `erp_employees`, `erp_assets`, `domain_entries`, `workspace_note_tasks`).
- **Dual-Database Parity:** Verified on both local SQLite (`data/janseva.db` WAL) and containerized PostgreSQL 16 (`janseva-postgres`, `76` public tables).

## Backup & Restore Verification
- **SQLite Isolated Roundtrip (`tests/test_v4.py`):** Verified SQLite backup/restore integrity in temporary test files cleanly.
- **Live PostgreSQL `pg_dump` Roundtrip:** Executed `pg_dump -U janseva janseva_ai`, created scratch DB `janseva_restore_test`, restored dump via `psql`, verified `SELECT count(*) FROM government_schemes;` returned `43`, and dropped `janseva_restore_test` without disturbing any host databases or `recallsearch-ai`.
- **Restart Persistence:** Created SKU `PG-PERSIST-01` via `POST /api/v4/erp/products`, restarted `janseva-postgres` and `janseva-backend`, and confirmed `PG-PERSIST-01` persisted cleanly via `GET /api/v4/erp/dashboard`.
