import io
import os
import sys
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw
import pytest
from pypdf import PdfReader, PdfWriter
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from app.core.config import get_settings
from app.services.live_research import validate_safe_outbound_url
from app.services.document_intel import get_ocr_capabilities

settings = get_settings()


def _h(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def _make_pdf_bytes(text_label: str, pages: int = 2) -> bytes:
    from reportlab.pdfgen import canvas
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    for i in range(1, pages + 1):
        c.drawString(72, 720, f"{text_label} - Page {i}")
        c.showPage()
    c.save()
    return buf.getvalue()


@pytest.mark.asyncio
async def test_standalone_mcp_stdio_transport():
    """Verify real MCP stdio client-server handshake, tools/list, tools/call, invalid args & unavailable tool."""
    backend_dir = str(Path(__file__).resolve().parents[1])
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "app.tools.mcp_stdio_server"],
        cwd=backend_dir,
        env={
            **os.environ,
            "DATABASE_URL": os.environ["DATABASE_URL"],
            "OLLAMA_ENABLED": "false",
        },
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            init_res = await session.initialize()
            assert init_res.server_info.name == "JanSeva AI MCP Tools"

            tools_res = await session.list_tools()
            tool_names = {t.name for t in tools_res.tools}
            assert "search_schemes" in tool_names
            assert "evaluate_eligibility" in tool_names
            assert "analyze_suspicious_message" in tool_names

            # Valid tool call
            call_ok = await session.call_tool("search_schemes", {"query": "MUDRA"})
            assert not call_ok.is_error
            assert "MUDRA" in str(call_ok.content)

            # Invalid argument (non-positive scheme_id)
            call_bad = await session.call_tool("get_required_documents", {"scheme_id": -5})
            assert call_bad.is_error is True

            # Unavailable tool
            call_missing = await session.call_tool("nonexistent_tool_xyz", {})
            assert call_missing.is_error is True


def test_ocr_and_encrypted_vault(client):
    caps = get_ocr_capabilities()
    assert caps["available"] is True
    assert "eng" in caps["languages"]
    assert "hin" in caps["languages"]
    assert "mar" in caps["languages"]

    demo = client.post("/api/auth/demo-login").json()
    token = demo["access_token"]

    # Render synthetic English image with sensitive ID for OCR + redaction verification
    img = Image.new("RGB", (640, 180), color=(255, 255, 255))
    draw = ImageDraw.Draw(img)
    draw.text((20, 40), "JANSEVA DEMO RECEIPT 2026", fill=(0, 0, 0))
    draw.text((20, 80), "SAMPLE ID 1234 5678 9012", fill=(0, 0, 0))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)

    up = client.post(
        "/api/documents/upload",
        files={"file": ("ocr_test.png", buf.getvalue(), "image/png")},
        headers=_h(token),
    )
    assert up.status_code == 201
    ext = up.json()["extraction"]
    assert ext["ocr_available"] is True
    assert ext["encrypted_at_rest"] is True
    assert "JANSEVA" in ext["extracted_text_redacted"].upper()
    assert "1234 5678 9012" not in ext["extracted_text_redacted"]

    # Validate & classify document
    doc_id = up.json()["id"]
    val = client.post(f"/api/documents/{doc_id}/validate", headers=_h(token))
    assert val.status_code == 200
    assert "validation_status" in val.json()


def test_pdf_utilities_and_bundle(client):
    demo = client.post("/api/auth/demo-login").json()
    token = demo["access_token"]

    pdf1 = _make_pdf_bytes("DocOne", pages=2)
    pdf2 = _make_pdf_bytes("DocTwo", pages=1)

    # Inspect
    insp = client.post(
        "/api/document-tools/inspect",
        files={"file": ("one.pdf", pdf1, "application/pdf")},
        headers=_h(token),
    )
    assert insp.status_code == 200
    assert insp.json()["page_count"] == 2

    # Merge
    merged = client.post(
        "/api/document-tools/merge",
        files=[("files", ("one.pdf", pdf1, "application/pdf")), ("files", ("two.pdf", pdf2, "application/pdf"))],
        headers=_h(token),
    )
    assert merged.status_code == 200
    assert len(PdfReader(io.BytesIO(merged.content)).pages) == 3

    # Split/extract page 2
    split = client.post(
        "/api/document-tools/split",
        files={"file": ("one.pdf", pdf1, "application/pdf")},
        data={"pages": "2", "compress": "true"},
        headers=_h(token),
    )
    assert split.status_code == 200
    assert len(PdfReader(io.BytesIO(split.content)).pages) == 1

    # Image to PDF
    img = Image.new("RGB", (200, 120), color=(240, 240, 240))
    ibuf = io.BytesIO()
    img.save(ibuf, format="PNG")
    i2p = client.post(
        "/api/document-tools/image-to-pdf",
        files=[("files", ("pic.png", ibuf.getvalue(), "image/png"))],
        headers=_h(token),
    )
    assert i2p.status_code == 200
    assert i2p.content.startswith(b"%PDF")

    # Upload a text doc & create ZIP bundle
    up = client.post(
        "/api/documents/upload",
        files={"file": ("bundle_doc.txt", b"Synthetic Udyam readiness note", "text/plain")},
        headers=_h(token),
    )
    doc_id = up.json()["id"]
    bun = client.post(
        "/api/document-tools/bundle",
        json={"title": "Test Application Bundle", "document_ids": [doc_id]},
        headers=_h(token),
    )
    assert bun.status_code == 201
    dl = client.get(f"/api/document-tools/bundles/{bun.json()['id']}/download", headers=_h(token))
    assert dl.status_code == 200
    with zipfile.ZipFile(io.BytesIO(dl.content)) as zf:
        assert "MANIFEST.json" in zf.namelist()
        assert "COVER_SUMMARY.txt" in zf.namelist()


def test_family_isolation_journeys_calendar_and_ssrf(client):
    u1 = client.post("/api/auth/register", json={"email": "fam1@example.com", "full_name": "Fam One", "password": "Password#123"}).json()
    u2 = client.post("/api/auth/register", json={"email": "fam2@example.com", "full_name": "Fam Two", "password": "Password#123"}).json()
    t1, t2 = u1["access_token"], u2["access_token"]

    # Requires permission confirmation
    no_perm = client.post(
        "/api/family",
        json={"display_name": "Riya", "relationship_label": "student", "permission_confirmed": False},
        headers=_h(t1),
    )
    assert no_perm.status_code == 400

    fp = client.post(
        "/api/family",
        json={"display_name": "Riya", "relationship_label": "student", "age": 19, "is_student": True, "state": "Maharashtra", "permission_confirmed": True},
        headers=_h(t1),
    )
    assert fp.status_code == 201
    fp_id = fp.json()["id"]

    # Cross-user isolation
    assert client.delete(f"/api/family/{fp_id}", headers=_h(t2)).status_code == 404
    assert client.post(f"/api/family/{fp_id}/activate", headers=_h(t2)).status_code == 404

    # Potential benefits for student family profile
    ben = client.get(f"/api/benefits?family_profile_id={fp_id}", headers=_h(t1))
    assert ben.status_code == 200
    assert any("Scholarship" in b["short_name"] or "NSP" in b["short_name"] for b in ben.json()["potential_benefits"])

    # Citizen Journey
    j = client.post("/api/journeys", json={"title": "Scholarship Journey"}, headers=_h(t1))
    assert j.status_code == 201
    j_list = client.get("/api/journeys", headers=_h(t1)).json()
    assert len(j_list[0]["steps"]) == 10

    # Calendar + ICS
    ev = client.post("/api/calendar", json={"title": "Prepare Income Cert", "event_date": "2026-12-28"}, headers=_h(t1))
    assert ev.status_code == 201
    ics = client.get(f"/api/calendar/{ev.json()['id']}/ics", headers=_h(t1))
    assert ics.status_code == 200
    assert "BEGIN:VCALENDAR" in ics.text

    # SSRF validation
    assert validate_safe_outbound_url("http://127.0.0.1:8060/api/health")[0] is False
    assert validate_safe_outbound_url("http://169.254.169.254/latest")[0] is False
    assert validate_safe_outbound_url("https://evil-domain.com")[0] is False
    assert validate_safe_outbound_url("https://www.myscheme.gov.in")[0] is True


def test_business_calculators_project_report_and_admin_eval(client):
    demo = client.post("/api/auth/demo-login").json()
    token = demo["access_token"]

    # Advanced EMI (including 0% interest edge case)
    emi0 = client.post(
        "/api/business/calculators/advanced-emi",
        json={"principal_inr": 120000, "annual_interest_rate_percent": 0, "tenure_months": 12},
    )
    assert emi0.status_code == 200
    assert emi0.json()["estimated_base_emi_inr"] == 10000.0

    # Working capital
    wc = client.post(
        "/api/business/calculators/working-capital",
        json={"monthly_revenue_inr": 300000, "monthly_operating_expense_inr": 150000, "inventory_days": 15, "receivable_days": 10, "payable_days": 5},
    )
    assert wc.status_code == 200
    assert wc.json()["operating_cycle_days"] == 20

    # Break-even negative margin guard
    be_neg = client.post(
        "/api/business/calculators/break-even",
        json={"fixed_monthly_cost_inr": 25000, "selling_price_per_unit_inr": 80, "variable_cost_per_unit_inr": 100, "expected_monthly_units": 300},
    )
    assert be_neg.status_code == 200
    assert be_neg.json()["break_even_viable"] is False

    # Cash flow CSV
    csv_r = client.post(
        "/api/business/calculators/cash-flow/csv",
        json={"opening_balance_inr": 50000, "monthly_sales_inr": 100000, "monthly_operating_expense_inr": 60000, "months": 6},
    )
    assert csv_r.status_code == 200
    assert "closing_balance_inr" in csv_r.text

    # Verified vs unverified subsidy
    sub_ok = client.post(
        "/api/business/calculators/subsidy",
        json={"scheme_slug": "pmegp-kvic", "project_cost_inr": 1000000, "area_type": "rural", "social_category": "obc", "sector": "manufacturing"},
    )
    assert sub_ok.json()["verified_formula"] is True
    assert sub_ok.json()["estimated_subsidy_inr"] == 350000.0

    sub_unv = client.post(
        "/api/business/calculators/subsidy",
        json={"scheme_slug": "state-innovation-grant-example", "project_cost_inr": 500000},
    )
    assert sub_unv.json()["verified_formula"] is False

    # 20-Section Business Project Report + PDF Download
    proj = client.post(
        "/api/business/projects",
        json={
            "business_name": "Sahyadri Foods (Demo)",
            "category": "Food Processing",
            "proposed_location": "Pune, Maharashtra",
            "description": "Small millet snacks micro-enterprise.",
            "products_services": "Roasted millet snacks",
            "own_contribution_inr": 100000,
            "monthly_revenue_assumption_inr": 180000,
            "monthly_operating_expense_inr": 110000,
            "expenses": [{"category": "equipment", "item_name": "Roaster", "amount_inr": 300000, "is_working_capital": False}],
        },
        headers=_h(token),
    )
    assert proj.status_code == 201
    rep = client.post(f"/api/business/projects/{proj.json()['id']}/report", headers=_h(token))
    assert rep.status_code == 201
    assert len(rep.json()["sections"]) == 20
    dl = client.get(f"/api/business/reports/{rep.json()['report_id']}/download", headers=_h(token))
    assert dl.status_code == 200
    assert dl.content.startswith(b"%PDF")

    # Form assistant & Grievance drafter
    frm = client.post("/api/forms/drafts", json={"title": "MUDRA Prep Form"}, headers=_h(token))
    assert frm.status_code == 201
    grv = client.post(
        "/api/grievance/draft",
        json={"draft_type": "status_follow_up", "language": "mr", "authority_name": "DIC Pune", "scheme_name": "CMEGP", "facts": "Submitted project proposal 30 days ago."},
        headers=_h(token),
    )
    assert grv.status_code == 200
    assert "CMEGP" in grv.json()["draft_text"]

    # Feedback & Admin Evaluation Lab + Backup
    fb = client.post("/api/feedback", json={"category": "scheme_info", "description": "Testing feedback workflow"}, headers=_h(token))
    assert fb.status_code == 201

    adm = client.post("/api/auth/login", json={"email": settings.ADMIN_USER_EMAIL, "password": settings.ADMIN_USER_PASSWORD}).json()
    t_adm = adm["access_token"]
    ev_run = client.post("/api/admin/evaluations/run", headers=_h(t_adm))
    assert ev_run.status_code == 200
    assert ev_run.json()["passed_cases"] == ev_run.json()["total_cases"]

    bkp = client.post("/api/admin/backup", headers=_h(t_adm))
    assert bkp.status_code == 200
    assert bkp.json()["ok"] is True
