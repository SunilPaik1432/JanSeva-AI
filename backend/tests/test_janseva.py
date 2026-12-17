from pathlib import Path
from app.core.config import get_settings
from app.db.session import SessionLocal
from app.retrieval.rag import NO_EVIDENCE_MESSAGE, hybrid_retrieve
from app.security.auth import hash_password, redact_sensitive_identifiers, verify_password
from app.services.eligibility import evaluate_all_schemes
from app.services.fraud import analyze_suspicious_content

settings = get_settings()


def _auth_header(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_health_endpoint(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert data["database"]["connected"] is True


def test_password_hashing():
    hashed = hash_password("CitizenPass#99")
    assert hashed != "CitizenPass#99"
    assert verify_password("CitizenPass#99", hashed) is True
    assert verify_password("WrongPass", hashed) is False


def test_auth_register_login_invalid_and_protected(client):
    # Unauthenticated protected route
    assert client.get("/api/auth/me").status_code == 401

    # Register user A
    r = client.post(
        "/api/auth/register",
        json={"email": "user.a@example.com", "full_name": "User A", "password": "Password#123", "language": "en"},
    )
    assert r.status_code == 201
    token_a = r.json()["access_token"]

    # Duplicate email fails
    dup = client.post(
        "/api/auth/register",
        json={"email": "user.a@example.com", "full_name": "User A2", "password": "Password#123", "language": "en"},
    )
    assert dup.status_code == 409

    # Invalid credentials fails
    bad = client.post("/api/auth/login", json={"email": "user.a@example.com", "password": "wrong"})
    assert bad.status_code == 401

    # Valid login succeeds
    ok = client.post("/api/auth/login", json={"email": "user.a@example.com", "password": "Password#123"})
    assert ok.status_code == 200
    assert client.get("/api/auth/me", headers=_auth_header(token_a)).status_code == 200


def test_cross_user_isolation_and_rbac(client):
    # Register two users
    r1 = client.post(
        "/api/auth/register",
        json={"email": "iso1@example.com", "full_name": "Iso One", "password": "Password#123"},
    )
    t1 = r1.json()["access_token"]

    r2 = client.post(
        "/api/auth/register",
        json={"email": "iso2@example.com", "full_name": "Iso Two", "password": "Password#123"},
    )
    t2 = r2.json()["access_token"]

    # User 1 creates checklist and application
    chk = client.post("/api/checklists", json={"title": "Private Checklist"}, headers=_auth_header(t1))
    assert chk.status_code == 201
    chk_id = chk.json()["id"]

    app_r = client.post("/api/applications", json={"scheme_name": "Private App"}, headers=_auth_header(t1))
    assert app_r.status_code == 201
    app_id = app_r.json()["id"]

    # User 2 cannot access or delete User 1's resources
    assert client.delete(f"/api/checklists/{chk_id}", headers=_auth_header(t2)).status_code == 404
    assert client.get(f"/api/applications/{app_id}/history", headers=_auth_header(t2)).status_code == 404

    # Citizen cannot access admin routes
    assert client.get("/api/admin/health", headers=_auth_header(t1)).status_code == 403

    # Admin login works on admin route
    adm = client.post(
        "/api/auth/login",
        json={"email": settings.ADMIN_USER_EMAIL, "password": settings.ADMIN_USER_PASSWORD},
    )
    assert adm.status_code == 200
    t_admin = adm.json()["access_token"]
    assert client.get("/api/admin/health", headers=_auth_header(t_admin)).status_code == 200


def test_scheme_search_filtering_sources_and_compare(client):
    r = client.get("/api/schemes/search?q=MUDRA")
    assert r.status_code == 200
    items = r.json()["items"]
    assert len(items) >= 1
    mudra_id = items[0]["id"]

    # State filter
    mh = client.get("/api/schemes?jurisdiction=state&state=Maharashtra")
    assert mh.status_code == 200
    assert any(x["slug"] == "maharashtra-cmegp" for x in mh.json()["items"])

    # Sources
    src = client.get(f"/api/schemes/{mudra_id}/sources")
    assert src.status_code == 200
    assert len(src.json()["sources"]) >= 1

    # Compare
    all_items = client.get("/api/schemes?page_size=4").json()["items"]
    cmp_r = client.post("/api/schemes/compare", json={"scheme_ids": [all_items[0]["id"], all_items[1]["id"]]})
    assert cmp_r.status_code == 200
    assert len(cmp_r.json()["schemes"]) == 2


def test_deterministic_eligibility_unknown_and_unverified():
    with SessionLocal() as db:
        # Empty profile should never mark verified rule-based schemes LIKELY_ELIGIBLE
        empty_res = evaluate_all_schemes(db, {})
        assert all(r["status"] != "LIKELY_ELIGIBLE" for r in empty_res)

        # Unverified example scheme must always require manual verification
        unv = [r for r in empty_res if r["slug"] == "state-innovation-grant-example"]
        assert len(unv) == 1
        assert unv[0]["status"] == "MANUAL_VERIFICATION_REQUIRED"

        # Farmer profile matches PM-KISAN
        farmer_res = evaluate_all_schemes(
            db,
            {"is_farmer": True, "has_landholding": True, "is_taxpayer": False, "age": 35},
        )
        pmk = next(r for r in farmer_res if r["slug"] == "pm-kisan")
        assert pmk["status"] == "LIKELY_ELIGIBLE"


def test_checklist_application_history_and_reports(client):
    demo = client.post("/api/auth/demo-login")
    assert demo.status_code == 200
    token = demo.json()["access_token"]

    schemes = client.get("/api/schemes").json()["items"]
    mudra = next(s for s in schemes if s["slug"] == "pm-mudra-yojana")

    # Create checklist from scheme
    chk = client.post("/api/checklists", json={"scheme_id": mudra["id"]}, headers=_auth_header(token))
    assert chk.status_code == 201
    chk_id = chk.json()["id"]

    lists = client.get("/api/checklists", headers=_auth_header(token)).json()
    target = next(c for c in lists if c["id"] == chk_id)
    first_item_id = target["items"][0]["id"]

    upd = client.patch(
        f"/api/checklists/{chk_id}/items/{first_item_id}",
        json={"status": "AVAILABLE", "notes": "Verified locally"},
        headers=_auth_header(token),
    )
    assert upd.status_code == 200
    assert upd.json()["status"] == "AVAILABLE"

    # Application tracker + history
    app_r = client.post(
        "/api/applications",
        json={"scheme_id": mudra["id"], "checklist_id": chk_id, "status": "PLANNING"},
        headers=_auth_header(token),
    )
    assert app_r.status_code == 201
    app_id = app_r.json()["id"]

    p_r = client.patch(
        f"/api/applications/{app_id}",
        json={"status": "READY_TO_APPLY", "history_note": "Documents ready"},
        headers=_auth_header(token),
    )
    assert p_r.status_code == 200

    hist = client.get(f"/api/applications/{app_id}/history", headers=_auth_header(token)).json()
    assert len(hist) == 2

    # PDF Report generation & download
    rep = client.post(
        "/api/reports",
        json={"report_type": "document_checklist", "checklist_id": chk_id, "title": "Test PDF Checklist"},
        headers=_auth_header(token),
    )
    assert rep.status_code == 201
    rep_id = rep.json()["id"]
    dl = client.get(f"/api/reports/{rep_id}/download", headers=_auth_header(token))
    assert dl.status_code == 200
    assert dl.headers["content-type"] == "application/pdf"
    assert dl.content.startswith(b"%PDF")


def test_fraud_detection_and_emi_calculator(client):
    res = analyze_suspicious_content(
        "URGENT! Guaranteed 100% government loan approval. Pay Rs 1500 advance processing fee and share OTP at https://pmkisan-claim-free.xyz",
        url="https://bit.ly/fake-govt",
    )
    assert res["classification"] == "Warning signs detected"
    codes = {i["code"] for i in res["indicators"]}
    assert "ADVANCE_FEE_REQUEST" in codes
    assert "OTP_OR_CREDENTIAL_REQUEST" in codes
    assert "GUARANTEED_APPROVAL_CLAIM" in codes
    assert "SHORTENED_URL" in codes

    # EMI calculator
    emi = client.post(
        "/api/loans/emi-calculator",
        json={"principal_inr": 500000, "annual_interest_rate_percent": 10.0, "tenure_months": 60, "subsidy_inr": 100000},
    )
    assert emi.status_code == 200
    assert emi.json()["net_financed_principal_inr"] == 400000.0
    assert emi.json()["estimated_monthly_emi_inr"] > 0


def test_rag_citations_fallback_and_upload_validation(client):
    with SessionLocal() as db:
        hits = hybrid_retrieve(db, "MUDRA Shishu Kishore Tarun loan", top_k=3)
        assert len(hits) >= 1
        assert all(h["source_url"].startswith("https://") for h in hits)

        # Unrelated query yields empty retrieval -> NO_EVIDENCE_MESSAGE
        none_hits = hybrid_retrieve(db, "xyznonexistentquantumscheme12345", top_k=3)
        assert none_hits == []

    # Chat fallback when Ollama is disabled/offline
    demo = client.post("/api/auth/demo-login")
    token = demo.json()["access_token"]
    chat = client.post(
        "/api/chat/messages",
        json={"message": "Tell me about PM MUDRA Yojana", "language": "en"},
        headers=_auth_header(token),
    )
    assert chat.status_code == 200
    body = chat.json()
    assert body["fallback_used"] is True
    assert len(body["citations"]) >= 1

    # Unrelated question triggers evidence guard
    unk = client.post(
        "/api/chat/messages",
        json={"message": "xyznonexistentquantumscheme9876", "language": "en"},
        headers=_auth_header(token),
    )
    assert unk.status_code == 200
    assert NO_EVIDENCE_MESSAGE in unk.json()["answer"] or "could not verify" in unk.json()["answer"].lower()

    # File upload validation + redaction
    bad_up = client.post(
        "/api/documents/upload",
        files={"file": ("malware.exe", b"MZ...", "application/octet-stream")},
        headers=_auth_header(token),
    )
    assert bad_up.status_code == 400

    txt_up = client.post(
        "/api/documents/upload",
        files={"file": ("sample_synthetic.txt", b"Udyam demo ID 1234 5678 9012 PAN ABCDE1234F", "text/plain")},
        headers=_auth_header(token),
    )
    assert txt_up.status_code == 201
    ext_txt = txt_up.json()["extraction"]["extracted_text_redacted"]
    assert "1234 5678 9012" not in ext_txt
    assert "ABCDE1234F" not in ext_txt
    assert "[REDACTED_ID_12]" in ext_txt
    assert "[REDACTED_TAX_ID]" in ext_txt
