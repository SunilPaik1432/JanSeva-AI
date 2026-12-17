"""Phase 5 Enterprise Backend Verification Suite:
105+ Schemes, Tax/GST/FD/RD/Prepayment Calculators, True Content-Removing PDF Redaction,
Word/Spreadsheet Safe AST Editors, Sharing, Persistent Jobs + Recovery,
25 Agents, Claim Validation, 36+ MCP Stdio Tools & 250-Case Evaluation Lab.
"""

import io
import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from pypdf import PdfReader
from reportlab.pdfgen import canvas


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


def test_v5_scheme_catalog_expanded_over_100(client: TestClient):
    res = client.get("/api/v1/schemes", params={"limit": 200})
    assert res.status_code == 200
    body = res.json()
    assert body["total"] >= 105
    slugs = [x["slug"] for x in body["items"]]
    assert len(slugs) == len(set(slugs))
    assert "paramparagat-krishi-vikas-yojana" in slugs
    assert "ayushman-vaya-vandana-70-plus" in slugs
    unver = [x for x in body["items"] if x["slug"] == "state-innovation-grant-example"]
    assert unver and unver[0]["verification_status"] == "UNVERIFIED"


def test_v5_tax_gst_deposit_and_prepayment(client: TestClient):
    tax = client.post(
        "/api/v5/finance/tax-compare",
        json={
            "annual_gross_income_inr": 1000000,
            "deductions_80c_80d_inr": 150000,
            "hra_or_home_loan_deduction_inr": 0,
            "is_salaried": True,
        },
    )
    assert tax.status_code == 200
    assert tax.json()["new_regime"]["estimated_total_tax_inr"] == 0.0

    gst = client.post(
        "/api/v5/finance/gst",
        json={
            "amount_inr": 1000,
            "gst_rate_percent": 18,
            "is_inclusive": False,
            "is_interstate": False,
        },
    )
    assert gst.status_code == 200
    assert gst.json()["cgst_inr"] == 90.0 and gst.json()["gross_total_inr"] == 1180.0

    dep = client.post(
        "/api/v5/finance/deposits",
        json={
            "calc_kind": "FD",
            "principal_or_monthly_inr": 100000,
            "annual_rate_percent": 7.5,
            "months": 12,
        },
    )
    assert dep.status_code == 200 and dep.json()["estimated_maturity_inr"] > 107000

    pre = client.post(
        "/api/v5/finance/debt-prepayment",
        json={
            "outstanding_inr": 500000,
            "annual_rate_percent": 10.0,
            "monthly_emi_inr": 12000,
            "extra_monthly_inr": 3000,
        },
    )
    assert (
        pre.status_code == 200
        and pre.json()["months_saved"] > 0
        and pre.json()["interest_saved_inr"] > 0
    )


def test_v5_true_content_removing_pdf_redaction(client: TestClient):
    h = _demo_headers(client)
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    c.drawString(
        72,
        720,
        "Citizen Name: Test Demo | Aadhaar: 1234-5678-9012 | SecretToken: ALPHA9988",
    )
    c.showPage()
    c.save()

    res = client.post(
        "/api/v5/office/redact-pdf",
        files={"file": ("secret_input.pdf", buf.getvalue(), "application/pdf")},
        data={
            "custom_terms": "ALPHA9988",
            "redact_id_patterns": "true",
            "redact_contact": "false",
        },
        headers=h,
    )
    assert res.status_code == 200
    assert res.headers.get("x-verified-zero-recoverable") == "true"

    reader = PdfReader(io.BytesIO(res.content))
    extracted = "\n".join((p.extract_text() or "") for p in reader.pages)
    assert "ALPHA9988" not in extracted
    assert "1234-5678-9012" not in extracted
    assert b"ALPHA9988" not in res.content
    assert "[REDACTED_TERM]" in extracted


def test_v5_workspace_editors_safe_ast_sharing_and_isolation(client: TestClient):
    h = _demo_headers(client)
    admin_h = _admin_headers(client)

    # Safe AST spreadsheet evaluation
    ev = client.post(
        "/api/v5/spreadsheet/evaluate",
        json={
            "grid": [
                [100, 200, "=SUM(A1:B1)"],
                [50, 150, "=AVG(A2:B2)"],
                ["=MAX(A1:B2)", "=__import__('os').system('echo pwn')", "=A1+B2"],
            ]
        },
        headers=h,
    )
    assert ev.status_code == 200
    grid_out = ev.json()["evaluated_grid"]
    assert grid_out[0][2] == 300.0
    assert grid_out[1][2] == 100.0
    assert grid_out[2][0] == 200.0
    assert str(grid_out[2][1]).startswith("#ERR:")
    assert grid_out[2][2] == 250.0

    # Persistent Word Doc + DOCX export + cross-user isolation
    wdoc = client.post(
        "/api/v5/workspace-docs",
        json={
            "doc_kind": "WORD_DOC",
            "title": "Project Checklist Draft",
            "content_json": {"markdown": "# Title\nPrepared safely."},
        },
        headers=h,
    )
    assert wdoc.status_code == 201
    wid = wdoc.json()["id"]
    exp = client.get(f"/api/v5/workspace-docs/{wid}/export?fmt=docx", headers=h)
    assert exp.status_code == 200 and exp.content[:2] == b"PK"

    # Admin cannot overwrite citizen's private doc
    cross = client.put(
        f"/api/v5/workspace-docs/{wid}",
        json={"doc_kind": "WORD_DOC", "title": "Hijack", "content_json": {}},
        headers=admin_h,
    )
    assert cross.status_code == 404

    # Share create & revoke
    for mode in ("READ_ONLY", "EDIT"):
        grant = client.post(
            "/api/v5/shares",
            headers=h,
            json={
                "target_email": "admin@janseva.example.org",
                "resource_type": "WORKSPACE_DOC",
                "resource_id": wid,
                "permission": mode,
            },
        ).json()
        assert grant["active"]
        shared = client.get("/api/v5/workspace-docs", headers=admin_h).json()
        assert any(d["id"] == wid and d["permission"] == mode for d in shared)
        assert (
            client.get(
                f"/api/v5/workspace-docs/{wid}/export", headers=admin_h
            ).status_code
            == 200
        )
        change = client.put(
            f"/api/v5/workspace-docs/{wid}",
            headers=admin_h,
            json={
                "title": "Collaborative draft",
                "doc_kind": "WORD_DOC",
                "content_json": {"markdown": "Draft"},
            },
        )
        assert change.status_code == (200 if mode == "EDIT" else 404)
        assert (
            client.post(f"/api/v5/shares/{grant['id']}/revoke", headers=h).status_code
            == 200
        )
        assert (
            client.get(
                f"/api/v5/workspace-docs/{wid}/export", headers=admin_h
            ).status_code
            == 404
        )
    forged = client.post(
        "/api/v5/shares",
        headers=admin_h,
        json={
            "target_email": "other@example.org",
            "resource_type": "WORKSPACE_DOC",
            "resource_id": wid,
        },
    )
    assert forged.status_code == 404
    sheet = client.post(
        "/api/v5/workspace-docs",
        headers=h,
        json={
            "title": "Ledger",
            "doc_kind": "SPREADSHEET",
            "content_json": {"grid": [[2, 3, "=A1+B1"]]},
        },
    ).json()
    csv = client.get(f"/api/v5/workspace-docs/{sheet['id']}/export", headers=h)
    assert csv.status_code == 200 and "5.0" in csv.text
    sh = client.post(
        "/api/v5/shares",
        json={
            "target_email": "peer@example.org",
            "resource_type": "WORKSPACE_DOC",
            "resource_id": wid,
            "permission": "READ_ONLY",
        },
        headers=h,
    )
    assert sh.status_code == 201
    rev = client.post(f"/api/v5/shares/{sh.json()['id']}/revoke", headers=h)
    assert rev.status_code == 200 and rev.json()["is_revoked"] is True


def test_v5_persistent_jobs_recovery_25_agents_validation_and_250_eval(
    client: TestClient,
):
    h = _demo_headers(client)
    admin_h = _admin_headers(client)

    # Job lifecycle + simulated failure -> retry
    j_fail = client.post(
        "/api/v5/jobs",
        json={
            "job_type": "GENERIC_TASK",
            "payload_json": {"simulate_failure": True},
            "run_immediately": True,
        },
        headers=h,
    )
    assert j_fail.status_code == 201 and j_fail.json()["status"] == "FAILED"
    jid = j_fail.json()["job_uuid"]
    j_retry = client.post(f"/api/v5/jobs/{jid}/retry", headers=h)
    assert j_retry.status_code == 200 and j_retry.json()["status"] == "COMPLETED"

    # Cross-user job isolation
    assert client.post(f"/api/v5/jobs/{jid}/cancel", headers=admin_h).status_code == 404

    # Interrupted recovery check (no stranded jobs initially -> 0, endpoint operational)
    rec = client.post("/api/v5/jobs/recover", headers=h)
    assert rec.status_code == 200

    # 25 specialized agent registry & claim validation
    agents = client.get("/api/v5/agents/directory").json()
    assert agents["total"] == 25
    api_paths = client.get("/openapi.json").json()["paths"]
    for agent in agents["agents"]:
        path = agent["endpoint"].split("?")[0]
        assert path == "/chat" or path in api_paths, agent
    val_bad = client.post(
        "/api/v5/ai/validate-claim",
        json={"claim_text": "Guaranteed approval if you pay advance fee"},
    ).json()
    assert val_bad["status"] == "CONTRADICTED"

    # 250-Case Evaluation Lab
    e250 = client.post("/api/v5/eval/run-250", headers=admin_h)
    assert e250.status_code == 200
    body = e250.json()
    assert len({case["case_id"] for case in body["cases"]}) == 250
    assert body["total_cases"] == 250 and body["passed_cases"] == 250, body[
        "sample_failures"
    ]


@pytest.mark.asyncio
async def test_v5_mcp_expanded_tool_registry_over_stdio():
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
            await session.initialize()
            tools = await session.list_tools()
            names = {t.name for t in tools.tools}
            assert len(names) >= 50
            assert "compare_income_tax_regimes" in names
            assert "evaluate_safe_spreadsheet_formula" in names
            assert "list_specialized_agents" in names
            res = await session.call_tool(
                "compare_income_tax_regimes", {"annual_gross_income_inr": 1000000}
            )
            assert not res.is_error
            assert "NEW_REGIME_LOWER_ESTIMATE" in str(
                res.content
            ) or "estimated_total_tax_inr" in str(res.content)


def test_queue_worker_and_security(client):
    from app.job_worker import process_one

    headers = _demo_headers(client)
    assert (
        client.post(
            "/api/v5/jobs", headers=headers, json={"job_type": "EVAL_250_BATCH"}
        ).status_code
        == 403
    )
    queued = client.post(
        "/api/v5/jobs",
        headers=headers,
        json={
            "job_type": "VERIFY_CATALOG_INTEGRITY",
            "run_immediately": False,
        },
    ).json()
    assert queued["status"] == "QUEUED"
    assert process_one()
    jobs = client.get("/api/v5/jobs", headers=headers).json()
    done = next(job for job in jobs if job["job_uuid"] == queued["job_uuid"])
    assert done["status"] == "COMPLETED" and done["result_json"]["total_schemes"] >= 105
    assert (
        client.post(
            "/api/v5/jobs/" + done["job_uuid"] + "/cancel", headers=headers
        ).status_code
        == 409
    )
    assert (
        client.post(
            "/api/v5/office/redact-pdf",
            headers=headers,
            files={"file": ("bad.pdf", b"bad")},
        ).status_code
        == 422
    )


def test_named_programme_beats_generic_savings_matches(client):
    response = client.post(
        "/api/ai/fact-check",
        headers=_demo_headers(client),
        json={
            "claim": "PMJDY provides zero-balance savings accounts with RuPay accident cover."
        },
    )
    assert response.status_code == 200
    assert response.json()["citations"][0]["url"].rstrip("/") == "https://pmjdy.gov.in"
    assert response.json()["verdict"] == "SUPPORTED"


def test_resident_marginal_relief_and_reference_year(client):
    request = {"annual_gross_income_inr": 1210000, "is_salaried": False}
    estimate = client.post("/api/v5/finance/tax-compare", json=request).json()[
        "new_regime"
    ]
    assert estimate["slab_tax_inr"] == 10000
    assert estimate["estimated_total_tax_inr"] == 10400
    request["assessment_year"] = "AY 2029-30"
    assert client.post("/api/v5/finance/tax-compare", json=request).status_code == 422


def test_grid_limits_and_admin_permissions(client):
    headers = _demo_headers(client)
    for path in ["/api/admin/health", "/api/admin/agent-runs", "/api/admin/sources"]:
        assert client.get(path, headers=headers).status_code == 403
    assert client.post("/api/v5/eval/run-250", headers=headers).status_code == 403
    sheet = "/api/v5/spreadsheet/evaluate"
    assert (
        client.post(sheet, headers=headers, json={"grid": [[0] * 257]}).status_code
        == 422
    )
    assert (
        client.post(
            "/api/v5/workspace-docs",
            headers=headers,
            json={
                "title": "Bad grid",
                "doc_kind": "SPREADSHEET",
                "content_json": {"grid": [["valid"], {"bad": 0}]},
            },
        ).status_code
        == 422
    )
    cells = [1] * 26 + [9, "=SUM(Z1:AA1)", "=1/0", "=1e309"]
    result = client.post(sheet, headers=headers, json={"grid": [cells]}).json()[
        "evaluated_grid"
    ][0]
    assert result[27] == 10
    assert all(str(cell).startswith("#ERR:") for cell in result[28:])
