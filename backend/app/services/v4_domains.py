"""Phase 4 Domain Modules: Agriculture, Banking/Tax/Compliance, Housing/Utilities, Rural/Disaster & Safe NL Analytics."""
from decimal import Decimal, ROUND_HALF_UP
import re
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session
from app.models import (
    ApplicationRecord,
    BusinessLedgerEntry,
    DomainEntry,
    ErpProduct,
    ErpTransaction,
    GovernmentScheme,
    User,
)
from app.security.auth import redact_sensitive_identifiers

ROUND_2 = Decimal("0.01")


def _d(val: float | int | str) -> Decimal:
    return Decimal(str(val or 0))


def _r2(val: Decimal) -> float:
    return float(val.quantize(ROUND_2, rounding=ROUND_HALF_UP))


def calculate_crop_budget_and_profit(
    crop_name: str,
    area_acres: float,
    seed_cost_inr: float,
    fertilizer_cost_inr: float,
    irrigation_labor_cost_inr: float,
    expected_yield_quintals: float,
    user_assumed_price_per_quintal_inr: float,
) -> Dict[str, Any]:
    """Deterministic farm crop profit calculator strictly using user-entered price assumptions."""
    total_cost = _d(seed_cost_inr) + _d(fertilizer_cost_inr) + _d(irrigation_labor_cost_inr)
    gross_rev = _d(expected_yield_quintals) * _d(user_assumed_price_per_quintal_inr)
    net_profit = gross_rev - total_cost
    breakeven_price = (total_cost / _d(expected_yield_quintals)) if expected_yield_quintals > 0 else Decimal("0")
    return {
        "crop_name": crop_name,
        "area_acres": area_acres,
        "total_input_cost_inr": _r2(total_cost),
        "projected_gross_revenue_inr": _r2(gross_rev),
        "projected_net_surplus_inr": _r2(net_profit),
        "breakeven_price_per_quintal_inr": _r2(breakeven_price),
        "price_source": "USER_ENTERED_ASSUMPTION",
        "official_links": [
            {"name": "e-NAM National Agriculture Market", "url": "https://www.enam.gov.in"},
            {"name": "Soil Health Card Portal", "url": "https://soilhealth.dac.gov.in"},
            {"name": "PM-KUSUM Portal", "url": "https://pmkusum.mnre.gov.in"},
        ],
        "disclaimer": "JanSeva AI does not invent mandi prices or crop weather. Values reflect strictly your entered assumptions.",
    }


def analyze_bank_statement_text(raw_text: str) -> Dict[str, Any]:
    """Local privacy-preserving transaction categorizer from pasted/uploaded CSV or statement lines."""
    redacted = redact_sensitive_identifiers(raw_text or "")
    lines = [ln.strip() for ln in redacted.splitlines() if ln.strip()][:200]
    credits = Decimal("0")
    debits = Decimal("0")
    categories: Dict[str, float] = {}
    parsed_rows: List[Dict[str, Any]] = []

    for ln in lines:
        nums = re.findall(r"([0-9]+(?:\.[0-9]{1,2})?)", ln.replace(",", ""))
        if not nums:
            continue
        amt = _d(nums[-1])
        low = ln.lower()
        is_credit = any(w in low for w in ("cr", "credit", "deposit", "salary", "sales", "receipt", "dbt"))
        cat = "General"
        if any(w in low for w in ("salary", "wages", "dbt", "subsidy")):
            cat = "Income / DBT"
        elif any(w in low for w in ("rent", "electricity", "water", "utility", "bill")):
            cat = "Utilities & Rent"
        elif any(w in low for w in ("emi", "loan", "interest")):
            cat = "Loan / EMI"
        elif any(w in low for w in ("raw", "inventory", "supplier", "stock")):
            cat = "Inventory / Supplies"
        elif any(w in low for w in ("sale", "customer", "pos", "invoice")):
            cat = "Sales Receipts"

        if is_credit:
            credits += amt
        else:
            debits += amt
        categories[cat] = round(categories.get(cat, 0.0) + float(amt), 2)
        parsed_rows.append({"line": ln[:90], "type": "CREDIT" if is_credit else "DEBIT", "category": cat, "amount_inr": _r2(amt)})

    return {
        "transactions_parsed": len(parsed_rows),
        "total_credits_inr": _r2(credits),
        "total_debits_inr": _r2(debits),
        "net_cashflow_inr": _r2(credits - debits),
        "category_breakdown": categories,
        "preview": parsed_rows[:25],
        "disclaimer": "Processed locally without bank credentials or OTPs. Verify figures against your official bank passbook.",
    }


def calculate_rent_vs_buy_and_solar(
    calc_kind: str,
    params: Dict[str, Any],
) -> Dict[str, Any]:
    if calc_kind == "rent_vs_buy":
        monthly_rent = _d(params.get("monthly_rent_inr", 15000))
        annual_rent_inc = _d(params.get("annual_rent_increase_pct", 5)) / Decimal("100")
        property_price = _d(params.get("property_price_inr", 3500000))
        down_payment = _d(params.get("down_payment_inr", 700000))
        loan_rate = _d(params.get("loan_rate_pct", 8.5)) / Decimal("1200")
        years = int(params.get("years", 10))
        months = years * 12

        total_rent = Decimal("0")
        cur_rent = monthly_rent
        for _ in range(years):
            total_rent += cur_rent * Decimal("12")
            cur_rent = cur_rent * (Decimal("1") + annual_rent_inc)

        principal = max(Decimal("0"), property_price - down_payment)
        if loan_rate > 0 and principal > 0:
            f = (Decimal("1") + loan_rate) ** months
            emi = principal * loan_rate * f / (f - Decimal("1"))
        else:
            emi = Decimal("0")
        total_buy_outflow = down_payment + (emi * Decimal(months))
        return {
            "calc_kind": "rent_vs_buy",
            "horizon_years": years,
            "estimated_total_rent_outflow_inr": _r2(total_rent),
            "estimated_monthly_emi_inr": _r2(emi),
            "estimated_total_ownership_outflow_inr": _r2(total_buy_outflow),
            "disclaimer": "Informational cost outflow comparison using user-supplied assumptions only. Property appreciation and stamp duty vary by state.",
        }

    # Rooftop solar bill & PM Surya Ghar subsidy payback reference
    monthly_units_kwh = float(params.get("monthly_units_kwh", 280))
    tariff_per_kwh = float(params.get("tariff_per_kwh_inr", 8.0))
    kw_capacity = float(params.get("solar_capacity_kw", 3.0))
    gross_system_cost = float(params.get("system_cost_inr", kw_capacity * 55000))

    # Verified PM Surya Ghar CFA subsidy structure (pmsuryaghar.gov.in)
    if kw_capacity <= 1.0:
        subsidy = kw_capacity * 30000.0
    elif kw_capacity <= 2.0:
        subsidy = 30000.0 + (kw_capacity - 1.0) * 30000.0
    else:
        subsidy = 78000.0
    net_cost = max(0.0, gross_system_cost - subsidy)
    monthly_generation_est = kw_capacity * 120.0  # ~120 units/kW/month per MNRE indicative estimate
    offset_units = min(monthly_units_kwh, monthly_generation_est)
    est_monthly_savings = round(offset_units * tariff_per_kwh, 2)
    payback_years = round(net_cost / (est_monthly_savings * 12.0), 1) if est_monthly_savings > 0 else None
    return {
        "calc_kind": "solar_rooftop",
        "solar_capacity_kw": kw_capacity,
        "verified_pmsuryaghar_subsidy_inr": round(subsidy, 2),
        "estimated_net_cost_inr": round(net_cost, 2),
        "estimated_monthly_bill_savings_inr": est_monthly_savings,
        "estimated_payback_years": payback_years,
        "official_portal": "https://pmsuryaghar.gov.in",
        "disclaimer": "Uses user-supplied electricity tariff and indicative 120 units/kW/month generation; confirm DISCOM net-metering rules.",
    }


DISASTER_AND_RURAL_DIRECTORY = {
    "disaster_portals": [
        {"name": "NDMA SACHET National Disaster Alert Portal", "url": "https://sachet.ndma.gov.in", "authority": "National Disaster Management Authority (NDMA)", "notes": "Official geo-targeted early warnings (IMD, CWC, INCOIS, FSI). JanSeva AI never simulates alerts."},
        {"name": "NDMA Preparedness Guidelines", "url": "https://ndma.gov.in", "authority": "NDMA, Government of India", "notes": "Do's and Don'ts for flood, drought, cyclone, earthquake & heatwave readiness."},
    ],
    "disaster_emergency_kit": [
        "Emergency identity & land copies (sealed waterproof pouch + encrypted digital copy)",
        "Essential prescription medicines & basic first-aid supplies (3-5 days)",
        "Battery/solar flashlight, power bank & spare batteries",
        "Bottled water & non-perishable dry rations",
        "Official helpline numbers: Emergency 112 | Cyber Helpline 1930 | State SDMA Control Room",
    ],
    "rural_social_safety_portals": [
        {"name": "MGNREGA Rural Employment Portal", "url": "https://nrega.nic.in", "authority": "Ministry of Rural Development"},
        {"name": "SVAMITVA Village Abadi Property Card", "url": "https://svamitva.nic.in", "authority": "Ministry of Panchayati Raj"},
        {"name": "NSAP Old Age / Widow Pension Portal", "url": "https://nsap.nic.in", "authority": "Ministry of Rural Development"},
        {"name": "e-Shram Unorganised Workers UAN", "url": "https://eshram.gov.in", "authority": "Ministry of Labour & Employment"},
        {"name": "Unique Disability ID (UDID)", "url": "https://www.swavlambancard.gov.in", "authority": "DEPwD, Ministry of Social Justice"},
        {"name": "PM Ujjwala Yojana (Clean LPG)", "url": "https://www.pmuy.gov.in", "authority": "Ministry of Petroleum & Natural Gas"},
    ],
    "compliance_portals": [
        {"name": "Income Tax e-Filing & Slabs", "url": "https://www.incometax.gov.in", "purpose": "Verify official FY ITR regimes, TDS, and filing due dates"},
        {"name": "GST Official Portal", "url": "https://www.gst.gov.in", "purpose": "Verify HSN rates, registration, and GSTR return due dates"},
        {"name": "Udyam MSME Registration", "url": "https://udyamregistration.gov.in", "purpose": "Free online MSME registration certificate"},
        {"name": "FoSCoS FSSAI Food Licensing", "url": "https://foscos.fssai.gov.in", "purpose": "Food business registration & license requirements"},
    ],
}


def run_safe_nl_analytics(db: Session, user: User, question: str) -> Dict[str, Any]:
    """Read-only structured ORM analytics scoped strictly to user.id + public catalog aggregates. Never runs raw LLM SQL."""
    q = (question or "").lower()
    if any(w in q for w in ("inventory", "stock", "product", "sku", "erp", "low stock")):
        prods = db.query(ErpProduct).filter(ErpProduct.user_id == user.id).all()
        low = [p.name for p in prods if p.quantity <= p.reorder_threshold]
        inv_val = sum(p.quantity * p.purchase_price_inr for p in prods)
        return {
            "scope": "ERP Inventory (User-Owned)",
            "total_skus": len(prods),
            "low_stock_items": low,
            "inventory_cost_valuation_inr": round(inv_val, 2),
            "execution_mode": "SAFE_ORM_ALLOWLIST",
        }
    if any(w in q for w in ("sale", "revenue", "expense", "ledger", "profit", "tx", "transaction")):
        txs = db.query(ErpTransaction).filter(ErpTransaction.user_id == user.id).all()
        sales = sum(t.total_inr for t in txs if t.tx_type == "SALE")
        purch = sum(t.total_inr for t in txs if t.tx_type in ("PURCHASE", "EXPENSE"))
        return {
            "scope": "ERP Transactions (User-Owned)",
            "transaction_count": len(txs),
            "total_sales_inr": round(sales, 2),
            "total_purchases_and_expenses_inr": round(purch, 2),
            "execution_mode": "SAFE_ORM_ALLOWLIST",
        }
    if any(w in q for w in ("application", "scheme", "catalog", "verified")):
        total_schemes = db.query(GovernmentScheme).count()
        verified_cnt = db.query(GovernmentScheme).filter(GovernmentScheme.verification_status == "VERIFIED").count()
        user_apps = db.query(ApplicationRecord).filter(ApplicationRecord.user_id == user.id).count()
        return {
            "scope": "Schemes & User Applications",
            "catalog_schemes_total": total_schemes,
            "verified_schemes_count": verified_cnt,
            "user_tracked_applications": user_apps,
            "execution_mode": "SAFE_ORM_ALLOWLIST",
        }

    # Default: user's Domain entries + Business ledger summary
    d_rows = db.query(DomainEntry).filter(DomainEntry.user_id == user.id).all()
    b_rows = db.query(BusinessLedgerEntry).filter(BusinessLedgerEntry.user_id == user.id).all()
    return {
        "scope": "Personal Domain & Business Ledger Summary",
        "domain_entries_count": len(d_rows),
        "domain_total_inr": round(sum(d.amount_inr for d in d_rows), 2),
        "business_ledger_entries_count": len(b_rows),
        "execution_mode": "SAFE_ORM_ALLOWLIST",
    }
