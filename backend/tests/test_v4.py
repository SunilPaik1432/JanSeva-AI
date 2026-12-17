"""Phase 4 Comprehensive Backend Test Suite: Hypothesis Financial Properties, ERP Transactions, Domains, Office, Backup & 100-Case Eval."""
import io
import os
import sqlite3
import tempfile
from fastapi.testclient import TestClient
from hypothesis import given, settings as h_settings, strategies as st
from docx import Document as DocxDocument
from app.services.business_suite import calculate_advanced_emi, calculate_break_even
from app.services.v4_domains import calculate_crop_budget_and_profit


def _demo_headers(client: TestClient) -> dict:
    r = client.post("/api/auth/demo-login")
    assert r.status_code == 200
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def _admin_headers(client: TestClient) -> dict:
    r = client.post("/api/auth/login", json={"email": "admin@janseva.example.org", "password": "JanSevaAdmin#2026"})
    assert r.status_code == 200
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@given(
    principal=st.floats(min_value=1000.0, max_value=10_000_000.0, allow_nan=False, allow_infinity=False),
    rate=st.floats(min_value=0.0, max_value=36.0, allow_nan=False, allow_infinity=False),
    months=st.integers(min_value=1, max_value=240),
)
@h_settings(max_examples=25)
def test_property_based_emi_conservation(principal: float, rate: float, months: int):
    res = calculate_advanced_emi(principal, rate, months)
    assert res["estimated_base_emi_inr"] >= 0
    assert res["estimated_total_repayment_inr"] + 1.0 >= principal


@given(
    yield_q=st.floats(min_value=1.0, max_value=500.0, allow_nan=False, allow_infinity=False),
    price=st.floats(min_value=100.0, max_value=20000.0, allow_nan=False, allow_infinity=False),
)
@h_settings(max_examples=20)
def test_property_based_crop_profit(yield_q: float, price: float):
    res = calculate_crop_budget_and_profit("Millet", 2.0, 2000, 3000, 5000, yield_q, price)
    expected_rev = round(yield_q * price, 2)
    assert abs(res["projected_gross_revenue_inr"] - expected_rev) <= 1.0
    assert round(res["projected_net_surplus_inr"] + 10000.0 - expected_rev, 2) <= 1.0


def test_v4_erp_transactional_integrity_and_isolation(client: TestClient):
    h = _demo_headers(client)
    admin_h = _admin_headers(client)

    prod = client.post(
        "/api/v4/erp/products",
        json={"sku": "BAK-001", "name": "Millet Rusk Pack", "quantity": 10, "purchase_price_inr": 40, "selling_price_inr": 75, "reorder_threshold": 3},
        headers=h,
    )
    assert prod.status_code == 201
    pid = prod.json()["id"]

    cust = client.post("/api/v4/erp/parties", json={"party_type": "CUSTOMER", "name": "Pune Mart"}, headers=h)
    assert cust.status_code == 201
    cid = cust.json()["id"]

    # POS Sale reduces inventory 10 -> 7 atomically
    sale = client.post(
        "/api/v4/erp/transactions",
        json={"tx_type": "SALE", "product_id": pid, "party_id": cid, "quantity": 3, "unit_price_inr": 75, "tax_percent": 5},
        headers=h,
    )
    assert sale.status_code == 201
    assert sale.json()["updated_stock"] == 7.0

    # Oversell rejected cleanly without mutating stock
    bad_sale = client.post(
        "/api/v4/erp/transactions",
        json={"tx_type": "SALE", "product_id": pid, "quantity": 50, "unit_price_inr": 75},
        headers=h,
    )
    assert bad_sale.status_code == 400

    # Cross-user ownership enforcement (Admin cannot sell Demo's product)
    cross = client.post(
        "/api/v4/erp/transactions",
        json={"tx_type": "SALE", "product_id": pid, "quantity": 1, "unit_price_inr": 75},
        headers=admin_h,
    )
    assert cross.status_code == 400

    # Reversal restores inventory 7 -> 9
    rev = client.post(
        "/api/v4/erp/transactions",
        json={"tx_type": "REVERSAL", "product_id": pid, "party_id": cid, "quantity": 2, "unit_price_inr": 75},
        headers=h,
    )
    assert rev.status_code == 201 and rev.json()["updated_stock"] == 9.0

    # Employee & Asset depreciation + Kanban task
    emp = client.post("/api/v4/erp/employees", json={"name": "Sample Staff", "role_title": "Baker", "monthly_salary_inr": 18000}, headers=h)
    assert emp.status_code == 201
    ast = client.post("/api/v4/erp/assets", json={"asset_name": "Bakery Oven", "purchase_cost_inr": 120000, "useful_life_years": 6}, headers=h)
    assert ast.status_code == 201

    dash = client.get("/api/v4/erp/dashboard", headers=h)
    assert dash.status_code == 200
    assert dash.json()["kpis"]["assets_count"] >= 1
    assert dash.json()["kpis"]["estimated_monthly_payroll_inr"] >= 18000

    tsk = client.post("/api/v4/erp/tasks-notes", json={"item_type": "TASK", "title": "Inspect Udyam Renewal", "priority": "HIGH"}, headers=h)
    assert tsk.status_code == 201
    upd = client.patch(f"/api/v4/erp/tasks-notes/{tsk.json()['id']}?status_value=DONE", headers=h)
    assert upd.status_code == 200 and upd.json()["status"] == "DONE"


def test_v4_domains_office_graphrag_eval_100_and_sqlite_backup_restore(client: TestClient):
    h = _demo_headers(client)
    admin_h = _admin_headers(client)

    # Catalog expanded to 43 schemes
    rs = client.get("/api/v1/schemes")
    assert rs.status_code == 200 and rs.json()["total"] >= 43

    # Bank statement local categorizer
    stmt = client.post(
        "/api/v4/domains/bank/analyze-statement",
        json={"raw_text": "2026-12-01 CR Sales Receipt 25000\n2026-12-02 DR Electricity Bill 2400"},
        headers=h,
    )
    assert stmt.status_code == 200
    assert stmt.json()["total_credits_inr"] == 25000.0
    assert stmt.json()["total_debits_inr"] == 2400.0

    # Domain Entry CRUD
    de = client.post(
        "/api/v4/domains/entries",
        json={"domain_type": "FARM_EXPENSE", "title": "Soil Seeds", "category": "Seeds", "amount_inr": 3500, "entry_date": "2026-12-10"},
        headers=h,
    )
    assert de.status_code == 201
    assert len(client.get("/api/v4/domains/entries?domain_type=FARM_EXPENSE", headers=h).json()) >= 1

    # Word DOCX + Safe CSV export + QR inspection
    docx_res = client.post("/api/v4/office/export-docx", json={"title": "Test Draft", "body_text": "Line A\nLine B"}, headers=h)
    assert docx_res.status_code == 200
    parsed_doc = DocxDocument(io.BytesIO(docx_res.content))
    assert any("Test Draft" in p.text for p in parsed_doc.paragraphs)

    csv_res = client.post("/api/v4/office/export-csv", json={"rows": [["Formula", "=1+1"]]}, headers=h)
    assert csv_res.status_code == 200 and b"'=1+1" in csv_res.content

    qr = client.post("/api/v4/office/inspect-qr", json={"payload_text": "https://bit.ly/fake-govt-qr"})
    assert qr.status_code == 200 and qr.json()["is_shortened_url"] is True

    # Safe Read-only NL Analytics & GraphRAG
    nl = client.post("/api/v4/ai/nl-analytics", json={"question": "Show my inventory stock valuation"}, headers=h)
    assert nl.status_code == 200 and nl.json()["execution_mode"] == "SAFE_ORM_ALLOWLIST"

    gr = client.post("/api/v4/ai/graph-rag", json={"query": "MUDRA loan"}, headers=h)
    assert gr.status_code == 200 and gr.json()["chunks_retrieved"] >= 1

    # 100-Case Evaluation Lab
    ev100 = client.post("/api/v4/admin/evaluations/run-100?mode=deterministic", headers=admin_h)
    assert ev100.status_code == 200
    assert ev100.json()["total_cases"] == 100
    assert ev100.json()["passed_cases"] == 100

    # Isolated Backup & Restore roundtrip check
    from app.core.config import get_settings
    bkp = client.post("/api/admin/backup", headers=admin_h)
    assert bkp.status_code == 200 and bkp.json()["ok"] is True
    bfile = get_settings().backup_path / bkp.json()["backup_file"]
    assert os.path.exists(bfile)
    with tempfile.TemporaryDirectory() as tmp:
        restored_path = os.path.join(tmp, "restored_verify.db")
        with open(bfile, "rb") as src, open(restored_path, "wb") as dst:
            dst.write(src.read())
        con = sqlite3.connect(restored_path)
        cnt = con.execute("SELECT count(*) FROM government_schemes").fetchone()[0]
        con.close()
        assert cnt >= 43
