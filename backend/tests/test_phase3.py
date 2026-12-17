"""Phase 3 Comprehensive Integration, Security, Rate-Limit, Migration & Functional Test Suite."""
import io
import os
import tempfile
import pyotp
from fastapi.testclient import TestClient
from reportlab.pdfgen import canvas
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.db.migrations import ensure_database_migrated
from app.security.rate_limit import rate_limiter
from app.services.model_router import MultiModelRouter
from app.services.semantic_cache import SemanticResponseCache


def _demo_headers(client: TestClient) -> dict:
    r = client.post("/api/auth/demo-login")
    assert r.status_code == 200
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def _admin_headers(client: TestClient) -> dict:
    r = client.post(
        "/api/auth/login",
        json={"email": "admin@janseva.example.org", "password": "JanSevaAdmin#2026"},
    )
    assert r.status_code == 200
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_alembic_clean_first_boot_sqlite():
    """Verify clean database initializes via Alembic upgrade head without create_all collision."""
    with tempfile.TemporaryDirectory() as tmp:
        db_path = os.path.join(tmp, "fresh_boot.db")
        url = f"sqlite:///{db_path}"
        orig_url = os.environ.get("DATABASE_URL")
        os.environ["DATABASE_URL"] = url
        from app.core.config import get_settings
        get_settings.cache_clear()
        try:
            eng = create_engine(url, connect_args={"check_same_thread": False})
            mode = ensure_database_migrated(eng)
            assert mode == "alembic_upgrade_head"
            with eng.connect() as conn:
                tables = {row[0] for row in conn.exec_driver_sql("SELECT name FROM sqlite_master WHERE type='table'")}
            assert "alembic_version" in tables
            assert "knowledge_entities" in tables
            assert "user_two_factor" in tables
            eng.dispose()
        finally:
            if orig_url is not None:
                os.environ["DATABASE_URL"] = orig_url
            else:
                os.environ.pop("DATABASE_URL", None)
            get_settings.cache_clear()


def test_rate_limit_burst_and_account_isolation(client: TestClient):
    """Verify HTTP 429 burst enforcement and separate account isolation."""
    rate_limiter.reset()
    # Account A hits auth_login limit (30) -> 31st returns 429
    last_status = 200
    for i in range(32):
        r = client.post(
            "/api/auth/login",
            json={"email": "burst_user_a@example.org", "password": "wrong"},
        )
        last_status = r.status_code
        if r.status_code == 429:
            break
    assert last_status == 429

    # Account B remains completely unaffected by Account A's burst!
    r_b = client.post(
        "/api/auth/login",
        json={"email": "admin@janseva.example.org", "password": "JanSevaAdmin#2026"},
    )
    assert r_b.status_code == 200
    rate_limiter.reset()


def test_model_router_circuit_breaker_and_semantic_cache():
    router = MultiModelRouter()
    sel = router.select_model("scheme_discovery")
    assert sel["model"] == "qwen2.5:3b"
    router.record_failure("qwen2.5:3b", 12000)
    router.record_failure("qwen2.5:3b", 12000)
    assert not router.is_circuit_available("qwen2.5:3b")
    failover = router.select_model("scheme_discovery")
    assert failover["model"] == "qwen3:4b"

    cache = SemanticResponseCache()
    stored = cache.store(
        query="What is MUDRA?",
        language="en",
        source_version_hash="v3test",
        prompt_version="v3",
        model_used="qwen2.5:3b",
        answer="PMMY provides loans up to ₹10 lakh.",
        citations=[{"title": "MUDRA", "url": "https://www.mudra.org.in", "verification_status": "VERIFIED"}],
        workflow="scheme_discovery",
        include_profile_context=False,
    )
    assert stored is True
    assert cache.lookup("What is MUDRA?", "en", "v3test", "v3", include_profile_context=False)["cache_hit"] is True
    # Private profile queries strictly bypass public cache
    assert cache.lookup("What is MUDRA?", "en", "v3test", "v3", include_profile_context=True) is None


def test_phase3_knowledge_graph_states_and_citizen_services(client: TestClient):
    h = _demo_headers(client)
    # 34 schemes in expanded catalog
    rs = client.get("/api/v1/schemes")
    assert rs.status_code == 200
    assert rs.json()["total"] >= 34

    # 28 States + 8 Union Territories
    st = client.get("/api/states-directory")
    assert st.status_code == 200
    assert st.json()["total_states"] == 28
    assert st.json()["total_union_territories"] == 8

    # Citizen Services & Certificates
    sv = client.get("/api/citizen-services")
    assert sv.status_code == 200
    assert len(sv.json()) >= 6

    # Knowledge Graph
    kg = client.get("/api/knowledge-graph?q=MUDRA")
    assert kg.status_code == 200
    assert len(kg.json()["nodes"]) > 0
    assert len(kg.json()["edges"]) > 0

    # Life events & Readiness Score
    le = client.get("/api/life-events/starting_business")
    assert le.status_code == 200
    assert len(le.json()["schemes"]) >= 3

    rd = client.get("/api/readiness-score", headers=h)
    assert rd.status_code == 200
    assert 0 <= rd.json()["total_score"] <= 100


def test_phase3_ai_studio_business_pro_docs_career_security_metrics(client: TestClient):
    h = _demo_headers(client)
    admin_h = _admin_headers(client)

    # AI Fact Checker, Deep Research, Workflow Builder, HITL Approval & 50-Case Eval Lab
    fc = client.post("/api/ai/fact-check", json={"claim": "Pay processing fee on whatsapp for guaranteed approval"}, headers=h)
    assert fc.status_code == 200
    assert fc.json()["verdict"] == "CONTRADICTED"

    dr = client.post("/api/ai/deep-research", json={"topic": "PM Surya Ghar subsidy", "language": "en"}, headers=h)
    assert dr.status_code == 200
    assert len(dr.json()["citations"]) >= 1

    wf = client.post(
        "/api/ai/workflows",
        json={"name": "Test Citizen Flow", "nodes_json": [{"id": "1", "type": "search_schemes"}, {"id": "2", "type": "check_eligibility"}]},
        headers=h,
    )
    assert wf.status_code == 201
    wf_run = client.post(f"/api/ai/workflows/{wf.json()['id']}/run", json={"query": "MUDRA"}, headers=h)
    assert wf_run.status_code == 200
    assert len(wf_run.json()["trace"]) == 2

    appr = client.post("/api/ai/approvals", json={"action_type": "report_export", "target_summary": "Export MSME DPR"}, headers=h)
    assert appr.status_code == 201
    dec = client.post(f"/api/ai/approvals/{appr.json()['id']}/decide", json={"status": "APPROVED"}, headers=h)
    assert dec.json()["status"] == "APPROVED"

    ev50 = client.post("/api/admin/evaluations/run-v3?mode=deterministic", headers=admin_h)
    assert ev50.status_code == 200
    assert ev50.json()["total_cases"] == 50
    assert ev50.json()["passed_cases"] == 50

    # Business Pro: P&L, Balance Sheet, XLSX & Sample Invoice PDF
    st = client.post("/api/business-pro/statements", json={"revenue_inr": 200000, "cogs_inr": 90000})
    assert st.status_code == 200
    assert st.json()["balance_sheet"]["accounting_identity_balanced"] is True

    xlsx = client.post("/api/business-pro/export-xlsx", json={"title": "TestBakery"})
    assert xlsx.status_code == 200
    assert xlsx.headers["content-type"].startswith("application/vnd.openxmlformats-officedocument")

    inv = client.post("/api/business-pro/sample-invoice-pdf", json={"seller_name": "Demo Unit", "buyer_name": "Sample Buyer"})
    assert inv.status_code == 200 and inv.content.startswith(b"%PDF")

    # Document Pro: Diff & Table PDF extraction & Rotate
    diff = client.post("/api/docs-pro/compare", json={"text_a": "line 1\nline 2", "text_b": "line 1\nline 3"}, headers=h)
    assert diff.status_code == 200 and diff.json()["added_lines"] == 1

    pdf_buf = io.BytesIO()
    c = canvas.Canvas(pdf_buf)
    c.drawString(50, 750, "Item   Qty   Amount")
    c.drawString(50, 730, "Flour   10   500")
    c.save()
    tbl = client.post("/api/docs-pro/extract-tables", files={"file": ("tbl.pdf", pdf_buf.getvalue(), "application/pdf")}, headers=h)
    assert tbl.status_code == 200 and tbl.json()["rows_detected"] >= 2

    # Career + RTI Communication + Security TOTP 2FA + Scoped API Key + SSRF Webhook Block + Metrics
    res_b = client.post(
        "/api/career/resume-builder",
        json={"full_name": "Aarav", "education": "B.Com", "skills": ["Excel"], "experience_summary": "2 yrs retail", "target_role": "Accountant"},
        headers=h,
    )
    assert res_b.status_code == 200 and "Aarav" in res_b.json()["resume_markdown"]

    rti = client.post(
        "/api/communication/draft",
        json={"comm_type": "RTI", "authority_name": "District Industries Centre Pune", "subject": "Application status", "applicant_name": "Aarav"},
        headers=h,
    )
    assert rti.status_code == 201 and "rtionline.gov.in" in rti.json()["body_text"]

    totp_setup = client.post("/api/security/2fa/setup", headers=h)
    assert totp_setup.status_code == 200
    code = pyotp.TOTP(totp_setup.json()["manual_secret"]).now()
    totp_ver = client.post("/api/security/2fa/verify", json={"code": code}, headers=h)
    assert totp_ver.status_code == 200 and totp_ver.json()["is_enabled"] is True

    ak = client.post("/api/developer/keys", json={"name": "CI Key", "scopes": ["read:schemes"]}, headers=h)
    assert ak.status_code == 201 and ak.json()["plaintext_key_once"].startswith("jsv_")

    ssrf_wh = client.post("/api/developer/webhooks", json={"name": "Bad", "target_url": "http://127.0.0.1:8060/evil"}, headers=h)
    assert ssrf_wh.status_code == 400

    metrics = client.get("/api/metrics")
    assert metrics.status_code == 200
    assert "janseva_http_requests_total" in metrics.text
