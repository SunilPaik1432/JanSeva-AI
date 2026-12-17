import os
import tempfile
from pathlib import Path

# Configure isolated test environment BEFORE importing app modules
_tmp_dir = Path(tempfile.mkdtemp(prefix="janseva_test_"))
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp_dir / 'test_janseva.db'}"
os.environ["UPLOAD_DIR"] = str(_tmp_dir / "uploads")
os.environ["REPORT_DIR"] = str(_tmp_dir / "reports")
os.environ["OLLAMA_ENABLED"] = "false"

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db.migrations import ensure_database_migrated
from app.db.session import SessionLocal, engine
from app.services.seed import seed_database


@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    ensure_database_migrated(engine)
    with SessionLocal() as db:
        seed_database(db, compute_embeddings=False)
    yield


@pytest.fixture()
def client():
    with TestClient(app) as c:
        yield c
