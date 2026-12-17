"""v6 platform verification: health alias, customizable dashboard, provider and storage abstractions."""
import uuid

from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.db.session import SessionLocal
from app.models import User
from app.services import ai_providers, storage


def _demo_headers(client: TestClient) -> dict:
    r = client.post("/api/auth/demo-login")
    assert r.status_code == 200
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def _new_user_headers(client: TestClient) -> dict:
    email = f"v6-{uuid.uuid4().hex[:10]}@janseva.example.org"
    r = client.post(
        "/api/auth/register",
        json={"email": email, "full_name": "V6 Test User", "password": "V6TestPass#2026", "language": "en"},
    )
    assert r.status_code == 201, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_v6_health_alias_and_status_contract(client: TestClient):
    api_health = client.get("/api/health")
    alias = client.get("/health")
    assert api_health.status_code == 200
    assert alias.status_code == 200
    assert alias.json()["status"] == api_health.json()["status"] == "ok"
    assert alias.json()["version"] == get_settings().APP_VERSION
    assert alias.json()["database"]["connected"] is True
    assert "X-Content-Type-Options" in alias.headers
    assert "X-Correlation-ID" in alias.headers


def test_v6_platform_status_requires_auth_and_reports_abstractions(client: TestClient):
    assert client.get("/api/v6/platform/status").status_code == 401
    h = _demo_headers(client)
    r = client.get("/api/v6/platform/status", headers=h)
    assert r.status_code == 200
    body = r.json()
    assert body["version"] == get_settings().APP_VERSION
    assert body["provider"]["active_provider"] in {"ollama", "openai_compatible", "deterministic"}
    assert body["provider"]["fallback"] in {"deterministic", None}
    assert "HOSTED_AI_API_KEY" not in r.text
    assert body["storage"]["backend"] == "local"
    assert body["storage"]["ready"] is True
    assert "configurable_storage" in body["capabilities"]


def test_v6_dashboard_profiles_crud_activation_and_isolation(client: TestClient):
    h = _demo_headers(client)
    other = _new_user_headers(client)

    first = client.get("/api/v6/dashboard", headers=h)
    assert first.status_code == 200
    active = first.json()["active_profile"]
    assert active["is_active"] is True
    assert "workspace_customizer" in active["layout_json"]["widget_order"]

    name = f"Student {uuid.uuid4().hex[:6]}"
    created = client.post(
        "/api/v6/dashboard/profiles",
        json={
            "name": name,
            "role_preset": "student",
            "layout_json": {"widget_order": ["metrics", "reminders", "unknown-widget"], "density": "compact"},
            "activate": True,
        },
        headers=h,
    )
    assert created.status_code == 201, created.text
    profile = created.json()
    assert profile["name"] == name
    assert profile["layout_json"]["widget_order"] == ["metrics", "reminders"]
    assert profile["is_active"] is True

    duplicate = client.post(
        "/api/v6/dashboard/profiles",
        json={"name": name, "role_preset": "student"},
        headers=h,
    )
    assert duplicate.status_code == 409

    profiles = client.get("/api/v6/dashboard/profiles", headers=h).json()["profiles"]
    assert sum(1 for p in profiles if p["is_active"]) == 1
    assert next(p for p in profiles if p["id"] == profile["id"])["is_active"] is True

    updated = client.put(
        f"/api/v6/dashboard/profiles/{profile['id']}",
        json={"name": name + " Updated", "layout_json": {"widget_order": ["metrics", "favorites"], "density": "comfortable"}},
        headers=h,
    )
    assert updated.status_code == 200
    assert updated.json()["name"].endswith(" Updated")
    assert updated.json()["layout_json"]["widget_order"] == ["metrics", "favorites"]

    activated = client.post(f"/api/v6/dashboard/profiles/{active['id']}/activate", headers=h)
    assert activated.status_code == 200 and activated.json()["is_active"] is True

    # Another account cannot list, update, activate or delete this profile.
    assert all(p["id"] != profile["id"] for p in client.get("/api/v6/dashboard/profiles", headers=other).json()["profiles"])
    assert client.put(f"/api/v6/dashboard/profiles/{profile['id']}", json={"name": "stolen"}, headers=other).status_code == 404
    assert client.post(f"/api/v6/dashboard/profiles/{profile['id']}/activate", headers=other).status_code == 404
    assert client.delete(f"/api/v6/dashboard/profiles/{profile['id']}", headers=other).status_code == 404

    deleted = client.delete(f"/api/v6/dashboard/profiles/{profile['id']}", headers=h)
    assert deleted.status_code == 200
    assert deleted.json()["active_profile"]["id"] == active["id"]


def test_v6_favorites_and_reminders_crud_validation_and_isolation(client: TestClient):
    h = _demo_headers(client)
    other = _new_user_headers(client)

    assert client.get("/api/v6/dashboard/favorites", headers=h).status_code == 200
    bad = client.post(
        "/api/v6/dashboard/favorites",
        json={"label": "Bad", "href": "javascript:alert(1)"},
        headers=h,
    )
    assert bad.status_code == 422
    bad_redirect = client.post(
        "/api/v6/dashboard/favorites",
        json={"label": "Bad", "href": "//evil.example"},
        headers=h,
    )
    assert bad_redirect.status_code == 422

    fav_res = client.post(
        "/api/v6/dashboard/favorites",
        json={"label": "My Schemes", "href": "/schemes", "category": "citizen", "sort_order": 2},
        headers=h,
    )
    assert fav_res.status_code == 201, fav_res.text
    fav = fav_res.json()
    assert fav["category"] == "CITIZEN"
    assert any(f["id"] == fav["id"] for f in client.get("/api/v6/dashboard", headers=h).json()["favorites"])
    assert client.delete(f"/api/v6/dashboard/favorites/{fav['id']}", headers=other).status_code == 404
    assert client.delete(f"/api/v6/dashboard/favorites/{fav['id']}", headers=h).status_code == 200

    invalid_date = client.post(
        "/api/v6/reminders",
        json={"title": "Bad date", "due_date": "2026-02-30"},
        headers=h,
    )
    assert invalid_date.status_code == 422
    bad_href = client.post(
        "/api/v6/reminders",
        json={"title": "Bad href", "due_date": "2026-12-31", "related_href": "https://evil.example"},
        headers=h,
    )
    assert bad_href.status_code == 422

    rem_res = client.post(
        "/api/v6/reminders",
        json={
            "title": "Submit scholarship documents",
            "notes": "Synthetic reminder",
            "due_date": "2026-01-01",
            "channel": "IN_APP",
            "related_href": "/documents",
        },
        headers=h,
    )
    assert rem_res.status_code == 201, rem_res.text
    rem = rem_res.json()
    assert rem["status"] == "OPEN" and rem["is_overdue"] is True

    dashboard = client.get("/api/v6/dashboard", headers=h).json()
    assert dashboard["summary"]["open_reminders_count"] >= 1
    assert any(r["id"] == rem["id"] for r in dashboard["reminders"])

    assert client.post(f"/api/v6/reminders/{rem['id']}/complete", headers=other).status_code == 404
    assert client.delete(f"/api/v6/reminders/{rem['id']}", headers=other).status_code == 404
    done = client.post(f"/api/v6/reminders/{rem['id']}/complete", headers=h)
    assert done.status_code == 200
    assert done.json()["status"] == "DONE"
    assert done.json()["completed_at"] is not None
    assert done.json()["is_overdue"] is False
    assert client.delete(f"/api/v6/reminders/{rem['id']}", headers=h).status_code == 200


def test_v6_storage_objects_local_upload_download_isolation(client: TestClient):
    assert client.get("/api/v6/storage/objects").status_code == 401
    h = _demo_headers(client)
    other = _new_user_headers(client)
    payload = b"v6 synthetic storage payload\n"

    uploaded = client.post(
        "/api/v6/storage/objects",
        files={"file": ("synthetic note.txt", payload, "text/plain")},
        headers=h,
    )
    assert uploaded.status_code == 201, uploaded.text
    obj = uploaded.json()
    assert obj["filename"] == "synthetic_note.txt"
    assert obj["size_bytes"] == len(payload)
    assert obj["backend"] == "local"
    assert len(obj["sha256"]) == 64

    listed = client.get("/api/v6/storage/objects", headers=h)
    assert listed.status_code == 200
    assert any(o["id"] == obj["id"] for o in listed.json()["objects"])
    assert all("object_key" in o for o in listed.json()["objects"])

    download = client.get(f"/api/v6/storage/objects/{obj['id']}/download", headers=h)
    assert download.status_code == 200
    assert download.content == payload
    assert "attachment" in download.headers.get("content-disposition", "")

    assert client.get(f"/api/v6/storage/objects/{obj['id']}/download", headers=other).status_code == 404
    assert client.delete(f"/api/v6/storage/objects/{obj['id']}", headers=other).status_code == 404
    assert client.delete(f"/api/v6/storage/objects/{obj['id']}", headers=h).status_code == 200
    assert client.get(f"/api/v6/storage/objects/{obj['id']}/download", headers=h).status_code == 404


def test_v6_database_storage_backend_roundtrip(monkeypatch):
    settings = get_settings().model_copy(update={"STORAGE_BACKEND": "database"})
    monkeypatch.setattr(storage, "get_settings", lambda: settings)
    with SessionLocal() as db:
        user = db.query(User).filter(User.email == settings.DEMO_USER_EMAIL).first()
        assert user is not None
        payload = b"database-backed synthetic object"
        obj = storage.put_object(db, user.id, "db-note.txt", "text/plain", payload)
        try:
            assert obj.backend == "database"
            assert obj.data == payload
            fetched = storage.get_object(db, user.id, obj.id)
            assert fetched is not None and storage.read_object(fetched) == payload
            assert storage.get_storage_status()["backend"] == "database"
        finally:
            storage.delete_object(db, obj)
            assert storage.get_object(db, user.id, obj.id) is None


def test_v6_hosted_provider_adapter_without_leaking_secret(monkeypatch):
    base = get_settings()
    hosted = base.model_copy(
        update={
            "AI_PROVIDER": "openai_compatible",
            "HOSTED_AI_BASE_URL": "https://hosted.example/v1",
            "HOSTED_AI_API_KEY": "test-secret-key-not-real",
            "HOSTED_AI_MODEL": "demo-model",
        }
    )
    monkeypatch.setattr(ai_providers, "get_settings", lambda: hosted)

    status = ai_providers.get_provider_status()
    assert status["available"] is True
    assert status["active_provider"] == "openai_compatible"
    assert "test-secret-key-not-real" not in str(status)

    captured = {}

    class FakeResponse:
        status_code = 200

        def json(self):
            return {
                "choices": [{"message": {"content": "Hosted synthetic answer"}}],
                "usage": {"total_tokens": 5},
            }

    class FakeClient:
        def __init__(self, timeout):
            captured["timeout"] = timeout

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def post(self, url, headers=None, json=None):
            captured["url"] = url
            captured["auth"] = headers.get("Authorization")
            captured["model"] = json.get("model")
            return FakeResponse()

    monkeypatch.setattr(ai_providers.httpx, "Client", FakeClient)
    result = ai_providers.complete_with_provider("system", "question")
    assert result["ok"] is True
    assert result["text"] == "Hosted synthetic answer"
    assert result["provider"] == "openai_compatible"
    assert captured["url"] == "https://hosted.example/v1/chat/completions"
    assert captured["model"] == "demo-model"
    assert captured["auth"] == "Bearer test-secret-key-not-real"
    assert "test-secret-key-not-real" not in str(result)

    incomplete = hosted.model_copy(update={"HOSTED_AI_API_KEY": ""})
    monkeypatch.setattr(ai_providers, "get_settings", lambda: incomplete)
    assert ai_providers.get_provider_status()["available"] is False
    missing = ai_providers.complete_with_provider("system", "question")
    assert missing["ok"] is False and "not fully configured" in missing["error"]

    deterministic = base.model_copy(update={"AI_PROVIDER": "deterministic"})
    monkeypatch.setattr(ai_providers, "get_settings", lambda: deterministic)
    assert ai_providers.get_provider_status()["available"] is True
    assert ai_providers.complete_with_provider("system", "question")["ok"] is False


def test_v6_public_demo_gate_and_production_hsts(client: TestClient, monkeypatch):
    import app.api.routes_auth as auth_routes

    monkeypatch.setattr(auth_routes.settings, "ENABLE_PUBLIC_DEMO", False)
    blocked = client.post("/api/auth/demo-login")
    assert blocked.status_code == 403
    assert "disabled" in blocked.json()["detail"]

    monkeypatch.setattr(auth_routes.settings, "SESSION_COOKIE_SECURE", True)
    health = client.get("/health")
    assert health.status_code == 200
    assert "strict-transport-security" in health.headers
    assert "permissions-policy" in health.headers
