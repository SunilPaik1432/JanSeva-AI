"""Phase 3 Business & Financial Suite Pro: Feasibility, Budget, Debt, Savings, GST/Tax, P&L, Balance Sheet, Scenarios, XLSX & Invoices."""
import io
import math
from typing import Any, Dict, List
import openpyxl
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def analyze_business_feasibility(
    monthly_revenue_inr: float,
    monthly_cost_inr: float,
    initial_capital_inr: float,
    own_contribution_inr: float,
    has_udyam: bool = False,
) -> Dict[str, Any]:
    net_monthly = monthly_revenue_inr - monthly_cost_inr
    payback_months = round(initial_capital_inr / net_monthly, 1) if net_monthly > 0 else None
    margin_pct = round((net_monthly / monthly_revenue_inr) * 100, 1) if monthly_revenue_inr > 0 else 0.0
    equity_ratio = round((own_contribution_inr / max(1.0, initial_capital_inr)) * 100, 1)

    score = 0
    if net_monthly > 0:
        score += 35
    if margin_pct >= 15:
        score += 20
    elif margin_pct >= 5:
        score += 10
    if equity_ratio >= 10:
        score += 20
    if payback_months is not None and payback_months <= 36:
        score += 15
    if has_udyam:
        score += 10

    band = "STRONG_FEASIBILITY_INDICATOR" if score >= 75 else "MODERATE_REVIEW_NEEDED" if score >= 45 else "HIGH_RISK_ASSUMPTIONS"
    return {
        "feasibility_score_100": score,
        "band": band,
        "net_monthly_surplus_inr": round(net_monthly, 2),
        "operating_margin_pct": margin_pct,
        "owner_equity_ratio_pct": equity_ratio,
        "estimated_payback_months": payback_months,
        "disclaimer": "Deterministic financial feasibility math from your user-entered assumptions only. Not bank loan approval.",
    }


def simulate_business_scenarios(base_revenue_inr: float, base_cost_inr: float, fixed_emi_inr: float) -> Dict[str, Any]:
    scenarios = []
    for name, rev_mult, cost_mult in [
        ("Conservative (-20% Rev, +10% Cost)", 0.80, 1.10),
        ("Base Case", 1.00, 1.00),
        ("Optimistic (+20% Rev, -5% Cost)", 1.20, 0.95),
    ]:
        rev = round(base_revenue_inr * rev_mult, 2)
        cost = round(base_cost_inr * cost_mult, 2)
        ebitda = round(rev - cost, 2)
        net_after_emi = round(ebitda - fixed_emi_inr, 2)
        dscr = round(ebitda / fixed_emi_inr, 2) if fixed_emi_inr > 0 else None
        scenarios.append({
            "scenario": name,
            "monthly_revenue_inr": rev,
            "monthly_operating_cost_inr": cost,
            "operating_profit_inr": ebitda,
            "net_after_emi_inr": net_after_emi,
            "debt_service_coverage_ratio": dscr,
        })
    return {"scenarios": scenarios}


def calculate_financial_calculators(calc_type: str, params: Dict[str, Any]) -> Dict[str, Any]:
    if calc_type == "gst":
        amount = float(params.get("amount_inr", 10000))
        rate = float(params.get("gst_rate_pct", 18))
        inclusive = bool(params.get("inclusive", False))
        if inclusive:
            base = round(amount / (1 + rate / 100), 2)
            tax = round(amount - base, 2)
            total = round(amount, 2)
        else:
            base = round(amount, 2)
            tax = round(amount * (rate / 100), 2)
            total = round(base + tax, 2)
        return {
            "calc_type": "gst",
            "base_amount_inr": base,
            "gst_rate_pct": rate,
            "cgst_inr": round(tax / 2, 2),
            "sgst_inr": round(tax / 2, 2),
            "total_gst_inr": tax,
            "total_amount_inr": total,
            "disclaimer": "Standard arithmetic GST calculation. Verify applicable HSN/SAC rate on cbic.gov.in.",
        }

    if calc_type == "savings_fd_rd":
        monthly_or_principal = float(params.get("amount_inr", 5000))
        annual_rate = float(params.get("annual_rate_pct", 7.0))
        months = int(params.get("months", 24))
        mode = params.get("mode", "rd")
        r = annual_rate / 100 / 12
        if mode == "fd":
            maturity = round(monthly_or_principal * ((1 + r) ** months), 2)
            invested = round(monthly_or_principal, 2)
        else:
            invested = round(monthly_or_principal * months, 2)
            maturity = round(monthly_or_principal * (((1 + r) ** months - 1) / r) * (1 + r), 2) if r > 0 else invested
        return {
            "calc_type": "savings_fd_rd",
            "mode": mode,
            "total_invested_inr": invested,
            "estimated_maturity_inr": maturity,
            "estimated_interest_inr": round(maturity - invested, 2),
        }

    if calc_type == "loan_affordability":
        monthly_income = float(params.get("monthly_income_inr", 40000))
        existing_emis = float(params.get("existing_emis_inr", 0))
        foir_ratio = float(params.get("max_emi_pct", 40)) / 100.0
        rate = float(params.get("annual_rate_pct", 11.0)) / 100 / 12
        months = int(params.get("tenure_months", 60))
        safe_emi = max(0.0, monthly_income * foir_ratio - existing_emis)
        if rate > 0 and safe_emi > 0:
            max_loan = safe_emi * (1 - (1 + rate) ** (-months)) / rate
        else:
            max_loan = safe_emi * months
        return {
            "calc_type": "loan_affordability",
            "max_comfortable_emi_inr": round(safe_emi, 2),
            "indicative_loan_amount_inr": round(max_loan, 2),
            "disclaimer": "Heuristic 40% FOIR affordability estimate only; lender underwriting policies vary.",
        }

    if calc_type == "personal_budget":
        income = float(params.get("monthly_income_inr", 30000))
        needs = float(params.get("needs_inr", 15000))
        wants = float(params.get("wants_inr", 6000))
        emi_debt = float(params.get("debt_inr", 3000))
        savings = round(income - (needs + wants + emi_debt), 2)
        return {
            "calc_type": "personal_budget",
            "monthly_income_inr": income,
            "total_outflow_inr": round(needs + wants + emi_debt, 2),
            "net_monthly_savings_inr": savings,
            "savings_rate_pct": round((savings / income) * 100, 1) if income > 0 else 0.0,
        }

    # Informational Tax Regime arithmetic comparison (illustrative slab reference)
    annual_income = float(params.get("annual_income_inr", 600000))
    taxable = max(0.0, annual_income - 75000)  # Illustrative standard deduction placeholder
    # Illustrative progressive calculation clearly labeled non-authoritative
    tax = 0.0
    slabs = [(300000, 0.0), (700000, 0.05), (1000000, 0.10), (1200000, 0.15), (1500000, 0.20), (1e12, 0.30)]
    prev = 0.0
    for cap, rate in slabs:
        if taxable > prev:
            part = min(taxable, cap) - prev
            tax += part * rate
            prev = cap
    return {
        "calc_type": "tax_estimate",
        "annual_income_inr": annual_income,
        "indicative_tax_before_rebate_inr": round(tax, 2),
        "disclaimer": "Informational tax arithmetic illustration ONLY. Confirm prevailing Finance Act slabs and rebates on incometax.gov.in.",
    }


def build_profit_loss_and_balance_sheet(
    revenue_inr: float,
    cogs_inr: float,
    operating_expenses_inr: float,
    interest_inr: float,
    cash_inr: float,
    inventory_inr: float,
    fixed_assets_inr: float,
    loans_payable_inr: float,
    accounts_payable_inr: float,
) -> Dict[str, Any]:
    gross_profit = revenue_inr - cogs_inr
    operating_profit = gross_profit - operating_expenses_inr
    net_profit = operating_profit - interest_inr

    total_assets = round(cash_inr + inventory_inr + fixed_assets_inr, 2)
    total_liabilities = round(loans_payable_inr + accounts_payable_inr, 2)
    owners_equity = round(total_assets - total_liabilities, 2)
    balanced = abs(total_assets - (total_liabilities + owners_equity)) < 0.01

    return {
        "profit_and_loss": {
            "revenue_inr": round(revenue_inr, 2),
            "cogs_inr": round(cogs_inr, 2),
            "gross_profit_inr": round(gross_profit, 2),
            "operating_expenses_inr": round(operating_expenses_inr, 2),
            "operating_profit_inr": round(operating_profit, 2),
            "interest_inr": round(interest_inr, 2),
            "net_profit_inr": round(net_profit, 2),
        },
        "balance_sheet": {
            "assets": {"cash_inr": cash_inr, "inventory_inr": inventory_inr, "fixed_assets_inr": fixed_assets_inr, "total_assets_inr": total_assets},
            "liabilities": {"loans_payable_inr": loans_payable_inr, "accounts_payable_inr": accounts_payable_inr, "total_liabilities_inr": total_liabilities},
            "equity_inr": owners_equity,
            "accounting_identity_balanced": balanced,
        },
    }


def export_business_workbook_xlsx(title: str, pl_bs: Dict[str, Any], scenarios: Dict[str, Any]) -> bytes:
    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "Profit & Loss"
    ws1.append(["JanSeva AI — Informational Financial Workbook", title])
    ws1.append(["Disclaimer", "User-entered planning model only; not audited statutory accounts."])
    ws1.append([])
    ws1.append(["Line Item", "Amount (INR)"])
    for k, v in pl_bs["profit_and_loss"].items():
        ws1.append([k.replace("_", " ").title(), v])

    ws2 = wb.create_sheet("Balance Sheet")
    ws2.append(["Category", "Item", "Amount (INR)"])
    for k, v in pl_bs["balance_sheet"]["assets"].items():
        ws2.append(["Asset", k.replace("_", " ").title(), v])
    for k, v in pl_bs["balance_sheet"]["liabilities"].items():
        ws2.append(["Liability", k.replace("_", " ").title(), v])
    ws2.append(["Equity", "Owner Equity (Assets - Liabilities)", pl_bs["balance_sheet"]["equity_inr"]])

    ws3 = wb.create_sheet("Scenarios")
    ws3.append(["Scenario", "Monthly Revenue", "Monthly Cost", "Operating Profit", "Net After EMI", "DSCR"])
    for sc in scenarios["scenarios"]:
        ws3.append([
            sc["scenario"],
            sc["monthly_revenue_inr"],
            sc["monthly_operating_cost_inr"],
            sc["operating_profit_inr"],
            sc["net_after_emi_inr"],
            sc["debt_service_coverage_ratio"] if sc["debt_service_coverage_ratio"] is not None else "N/A",
        ])

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def generate_sample_invoice_pdf(
    doc_kind: str,
    seller_name: str,
    buyer_name: str,
    invoice_number: str,
    items: List[Dict[str, Any]],
    gst_rate_pct: float = 18.0,
) -> bytes:
    """Generate a cleanly labeled Sample Invoice or Sample Quotation PDF."""
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    w, h = A4
    y = h - 50
    c.setFont("Helvetica-Bold", 15)
    c.drawString(50, y, f"SAMPLE {doc_kind.upper()} — {invoice_number}")
    y -= 20
    c.setFont("Helvetica", 9)
    c.drawString(50, y, "Generated via JanSeva AI Business Studio (Informational Template — Verify tax compliance separately)")
    y -= 28
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, f"From: {seller_name[:70]}")
    y -= 16
    c.drawString(50, y, f"To:   {buyer_name[:70]}")
    y -= 28

    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, y, "Item / Description")
    c.drawString(300, y, "Qty")
    c.drawString(360, y, "Unit Price")
    c.drawString(450, y, "Line Total")
    y -= 16
    c.setFont("Helvetica", 10)

    subtotal = 0.0
    for it in items[:20]:
        qty = float(it.get("qty", 1))
        price = float(it.get("unit_price", 0))
        line_total = round(qty * price, 2)
        subtotal += line_total
        c.drawString(50, y, str(it.get("name", "Item"))[:42])
        c.drawString(300, y, str(qty))
        c.drawString(360, y, f"{price:,.2f}")
        c.drawString(450, y, f"{line_total:,.2f}")
        y -= 16
        if y < 90:
            c.showPage()
            y = h - 60

    tax = round(subtotal * (gst_rate_pct / 100.0), 2)
    grand = round(subtotal + tax, 2)
    y -= 12
    c.setFont("Helvetica-Bold", 10)
    c.drawString(320, y, f"Subtotal: INR {subtotal:,.2f}")
    y -= 16
    c.drawString(320, y, f"GST ({gst_rate_pct}%): INR {tax:,.2f}")
    y -= 16
    c.drawString(320, y, f"Total: INR {grand:,.2f}")
    c.save()
    return buf.getvalue()
