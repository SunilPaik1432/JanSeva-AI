"""Alembic-first database initialization and migration runner."""
from pathlib import Path
from alembic import command
from alembic.config import Config
from sqlalchemy import inspect
from app.core.config import get_settings
from app.db.session import Base, engine


def ensure_database_migrated(db_engine=None) -> str:
    """Run Alembic migrations cleanly on startup before any ORM queries.

    For in-memory SQLite (:memory:) unit test engines, falls back to SQLAlchemy
    metadata creation. For file SQLite or PostgreSQL, runs `alembic upgrade head`
    so schema creation and incremental upgrades follow one authoritative path.
    """
    target_engine = db_engine or engine
    url_str = target_engine.url.render_as_string(hide_password=False)
    if ":memory:" in url_str:
        import app.models  # noqa: F401
        Base.metadata.create_all(bind=target_engine)
        return "memory_create_all"

    backend_root = Path(__file__).resolve().parents[2]
    ini_path = backend_root / "alembic.ini"
    if not ini_path.exists():
        import app.models  # noqa: F401
        Base.metadata.create_all(bind=target_engine)
        return "fallback_create_all"

    import app.models  # noqa: F401
    insp = inspect(target_engine)
    existing_tables = set(insp.get_table_names())

    cfg = Config(str(ini_path))
    cfg.set_main_option("script_location", str(backend_root / "alembic"))
    cfg.set_main_option("sqlalchemy.url", url_str.replace("%", "%%"))

    # If database was previously created without Alembic (e.g. legacy local file or fixture),
    # stamp matching revision cleanly when core tables exist without alembic_version,
    # then run upgrade head to apply any newer revisions cleanly.
    if existing_tables and "alembic_version" not in existing_tables and "users" in existing_tables:
        if "knowledge_entities" in existing_tables:
            command.stamp(cfg, "head")
            return "alembic_stamped_head"
        else:
            command.stamp(cfg, "9d2a94d23b05")

    command.upgrade(cfg, "head")
    return "alembic_upgrade_head"
