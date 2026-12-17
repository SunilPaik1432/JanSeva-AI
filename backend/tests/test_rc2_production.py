"""Fresh production startup with an isolated database and no login fixtures."""
import os
import subprocess
import sys


def test_production_startup(tmp_path):
    env = dict(os.environ, APP_ENV="production", SESSION_COOKIE_SECURE="true",
               SECRET_KEY=os.urandom(32).hex(), ENABLE_PUBLIC_DEMO="false",
               DATABASE_URL=f"sqlite:///{tmp_path / 'fresh.db'}", TRUSTED_HOSTS="api.example.org")
    subprocess.run([sys.executable, "-c", """
from fastapi.testclient import TestClient
from app.main import app
from app.db.session import SessionLocal, get_db
from app.services.seed import User
from unittest.mock import Mock
with TestClient(app, base_url="https://api.example.org") as client:
    assert client.get("/ready").status_code == 200
    assert client.get("/ready", headers={"Host":"invalid.example"}).status_code == 400
    with SessionLocal() as db:
        assert db.query(User).count() == 0
    broken = Mock()
    broken.execute.side_effect = RuntimeError("private error")
    app.dependency_overrides[get_db] = lambda: broken
    response = client.get("/ready")
    assert response.status_code == 503 and "private error" not in response.text
"""], env=env, check=True, timeout=120)
