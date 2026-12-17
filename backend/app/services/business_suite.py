"""Deterministic MSME financial calculators, readiness assessment, and 20-section project report builder."""
import csv
import io
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session
from app.models import BusinessProject, GovernmentScheme
from app.services.ollama_client import generate_chat_completion
from app.services.reports import generate_pdf_report


def calculate_advanced_emi(
    principal_inr: float,
    annual_interest_rate_percent: float,
    tenure_months: int,
    subsidy_inr: float = 0.0,
    monthly_prepayment_inr: float = 0.0,
) -> Dict[str, Any]:
    if principal_inr <= 0 or tenure_months < 1 or annual_interest_rate_percent < 0 or subsidy_inr < 0 or monthly_prepayment_inr < 0:
        raise ValueError("Invalid negative or zero loan parameters")

    net_principal = max(0.0, principal_inr - subsidy_inr)
    r = (annual_interest_rate_percent / 12.0) / 100.0

    if net_principal == 0:
        base_emi = 0.0
    elif r == 0:
        base_emi = net_principal / tenure_months
    else:
        factor = (1 + r) ** tenure_months
        denom = factor - 1
        base_emi = (net_principal * r * factor / denom) if denom > 1e-12 else (net_principal / tenure_months)

    schedule: List[Dict[str, Any]] = []
    balance = net_principal
    total_interest = 0.0
    total_paid = 0.0
    month = 0
    while balance > 0.01 and month < tenure_months:
        month += 1
        interest_part = balance * r
        principal_part = min(balance, max(0.0, base_emi - interest_part) + monthly_prepayment_inr)
        payment = interest_part + principal_part
        balance = max(0.0, balance - principal_part)
        total_interest += interest_part
        total_paid += payment
        if month <= 24 or month == tenure_months or balance <= 0.01:
            schedule.append({
                "month": month,
                "payment_inr": round(payment, 2),
                "principal_component_inr": round(principal_part, 2),
                "interest_component_inr": round(interest_part, 2),
                "closing_balance_inr": round(balance, 2),
            })

    return {
        "gross_principal_inr": round(principal_inr, 2),
        "assumed_subsidy_inr": round(subsidy_inr, 2),
        "net_financed_principal_inr": round(net_principal, 2),
        "user_supplied_annual_rate_percent": annual_interest_rate_percent,
        "requested_tenure_months": tenure_months,
        "actual_payoff_months": month,
        "estimated_base_emi_inr": round(base_emi, 2),
        "estimated_total_interest_inr": round(total_interest, 2),
        "estimated_total_repayment_inr": round(total_paid, 2),
        "schedule_preview": schedule,
        "assumptions": "Monthly reducing balance based strictly on user-supplied interest rate and prepayment.",
        "disclaimer": "Estimate only; not a bank quotation or sanction guarantee.",
    }


def calculate_working_capital(
    monthly_revenue_inr: float,
    monthly_operating_expense_inr: float,
    inventory_days: int,
    receivable_days: int,
    payable_days: int,
    existing_funds_inr: float = 0.0,
    safety_buffer_percent: float = 10.0,
) -> Dict[str, Any]:
    if monthly_revenue_inr < 0 or monthly_operating_expense_inr < 0 or inventory_days < 0 or receivable_days < 0 or payable_days < 0:
        raise ValueError("Inputs must be non-negative")

    daily_opex = monthly_operating_expense_inr / 30.0
    daily_rev = monthly_revenue_inr / 30.0
    operating_cycle_days = max(0, inventory_days + receivable_days - payable_days)
    inventory_req = daily_opex * inventory_days
    receivables_req = daily_rev * receivable_days
    payables_offset = daily_opex * payable_days
    gross_wc = max(0.0, inventory_req + receivables_req - payables_offset)
    buffered_wc = gross_wc * (1.0 + safety_buffer_percent / 100.0)
    wc_gap = max(0.0, buffered_wc - existing_funds_inr)

    return {
        "operating_cycle_days": operating_cycle_days,
        "estimated_inventory_requirement_inr": round(inventory_req, 2),
        "estimated_receivables_inr": round(receivables_req, 2),
        "estimated_payables_offset_inr": round(payables_offset, 2),
        "gross_working_capital_inr": round(gross_wc, 2),
        "buffered_working_capital_inr": round(buffered_wc, 2),
        "existing_funds_inr": round(existing_funds_inr, 2),
        "estimated_working_capital_gap_inr": round(wc_gap, 2),
        "formula": "Net Cycle = Inventory Days + Receivable Days - Payable Days; WC Gap = max(0, (Inventory + Receivables - Payables)*(1+buffer%) - Existing Funds)",
        "disclaimer": "User-assumption estimate only. Does not represent bank-sanctioned working capital limit.",
    }


def calculate_project_cost(
    expenses: List[Dict[str, Any]],
    own_contribution_inr: float = 0.0,
    contingency_percent: float = 5.0,
) -> Dict[str, Any]:
    setup_cost = sum(float(e.get("amount_inr", 0)) for e in expenses if not e.get("is_working_capital"))
    working_cap = sum(float(e.get("amount_inr", 0)) for e in expenses if e.get("is_working_capital"))
    contingency = (setup_cost + working_cap) * (contingency_percent / 100.0)
    total_requirement = setup_cost + working_cap + contingency
    funding_gap = max(0.0, total_requirement - own_contribution_inr)
    return {
        "total_setup_cost_inr": round(setup_cost, 2),
        "initial_working_capital_inr": round(working_cap, 2),
        "contingency_inr": round(contingency, 2),
        "total_funding_requirement_inr": round(total_requirement, 2),
        "user_own_contribution_inr": round(own_contribution_inr, 2),
        "estimated_funding_gap_inr": round(funding_gap, 2),
        "disclaimer": "Project cost summary based on user entries. Scheme-specific own contribution rules must be verified on official portals.",
    }


def calculate_break_even(
    fixed_monthly_cost_inr: float,
    selling_price_per_unit_inr: float,
    variable_cost_per_unit_inr: float,
    expected_monthly_units: float,
) -> Dict[str, Any]:
    if fixed_monthly_cost_inr < 0 or selling_price_per_unit_inr < 0 or variable_cost_per_unit_inr < 0 or expected_monthly_units < 0:
        raise ValueError("Inputs must be non-negative")

    contribution_margin = selling_price_per_unit_inr - variable_cost_per_unit_inr
    expected_revenue = selling_price_per_unit_inr * expected_monthly_units
    expected_var_cost = variable_cost_per_unit_inr * expected_monthly_units
    expected_profit = expected_revenue - expected_var_cost - fixed_monthly_cost_inr

    if contribution_margin <= 0:
        return {
            "contribution_margin_per_unit_inr": round(contribution_margin, 2),
            "break_even_viable": False,
            "break_even_units": None,
            "break_even_revenue_inr": None,
            "expected_monthly_profit_or_loss_inr": round(expected_profit, 2),
            "warning": "Contribution margin is zero or negative; break-even cannot be reached without raising price or lowering variable cost.",
        }

    be_units = fixed_monthly_cost_inr / contribution_margin
    be_revenue = be_units * selling_price_per_unit_inr
    return {
        "contribution_margin_per_unit_inr": round(contribution_margin, 2),
        "break_even_viable": True,
        "break_even_units": round(be_units, 2),
        "break_even_revenue_inr": round(be_revenue, 2),
        "expected_monthly_revenue_inr": round(expected_revenue, 2),
        "expected_monthly_profit_or_loss_inr": round(expected_profit, 2),
        "disclaimer": "Deterministic break-even projection based solely on user assumptions.",
    }


def calculate_cash_flow(
    opening_balance_inr: float,
    monthly_sales_inr: float,
    other_monthly_income_inr: float,
    monthly_operating_expense_inr: float,
    monthly_inventory_expense_inr: float,
    monthly_loan_emi_inr: float,
    initial_capex_inr: float = 0.0,
    months: int = 12,
) -> Dict[str, Any]:
    if months not in (6, 12):
        months = 12 if months > 6 else 6
    rows = []
    balance = opening_balance_inr
    negative_months = []
    for m in range(1, months + 1):
        capex = initial_capex_inr if m == 1 else 0.0
        inflow = monthly_sales_inr + other_monthly_income_inr
        outflow = monthly_operating_expense_inr + monthly_inventory_expense_inr + monthly_loan_emi_inr + capex
        closing = balance + inflow - outflow
        if closing < 0:
            negative_months.append(m)
        rows.append({
            "month": m,
            "opening_balance_inr": round(balance, 2),
            "total_inflow_inr": round(inflow, 2),
            "total_outflow_inr": round(outflow, 2),
            "closing_balance_inr": round(closing, 2),
        })
        balance = closing

    return {
        "months": months,
        "projection": rows,
        "negative_cashflow_months": negative_months,
        "warning": f"Negative closing balance projected in month(s): {negative_months}" if negative_months else None,
        "disclaimer": "Cash-flow table reflects user-entered assumptions only, not verified market demand.",
    }


def cash_flow_to_csv(projection: List[Dict[str, Any]]) -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(
        buf,
        fieldnames=["month", "opening_balance_inr", "total_inflow_inr", "total_outflow_inr", "closing_balance_inr"],
    )
    writer.writeheader()
    writer.writerows(projection)
    return buf.getvalue()


def estimate_verified_subsidy(
    db: Session,
    scheme_slug: str,
    project_cost_inr: float,
    area_type: str = "urban",
    social_category: str = "general",
    sector: str = "manufacturing",
) -> Dict[str, Any]:
    """Calculate subsidy estimate ONLY for verified schemes with confirmed formulas."""
    scheme = db.query(GovernmentScheme).filter(GovernmentScheme.slug == scheme_slug).first()
    if not scheme:
        return {"verified_formula": False, "message": "Scheme not found."}

    if scheme.verification_status != "VERIFIED" or scheme_slug not in ("pmegp-kvic", "maharashtra-cmegp"):
        return {
            "scheme_name": scheme.official_name,
            "verified_formula": False,
            "message": "Subsidy calculation requires confirmation from the official scheme authority.",
            "source_url": scheme.official_application_url,
            "verification_status": scheme.verification_status,
        }

    cap = 5_000_000.0 if sector == "manufacturing" else 2_000_000.0
    eligible_cost = min(project_cost_inr, cap)
    is_special = social_category.lower() in ("sc", "st", "obc", "women", "minority", "divyang", "ex-servicemen")
    if area_type == "rural":
        rate = 0.35 if is_special else 0.25
    else:
        rate = 0.25 if is_special else 0.15

    own_contrib_rate = 0.05 if is_special else 0.10
    est_subsidy = eligible_cost * rate
    est_own = eligible_cost * own_contrib_rate

    return {
        "scheme_name": scheme.official_name,
        "verified_formula": True,
        "applied_rule": f"{int(rate*100)}% Margin Money Subsidy ({area_type}, {'Special' if is_special else 'General'} category); sector cap ₹{int(cap):,}",
        "eligible_project_cost_inr": round(eligible_cost, 2),
        "estimated_subsidy_inr": round(est_subsidy, 2),
        "estimated_beneficiary_contribution_inr": round(est_own, 2),
        "source_url": scheme.official_application_url,
        "exclusions": scheme.exclusions,
        "manual_verification_required": True,
        "disclaimer": "Estimate based on official published subsidy slabs; actual margin money sanction is decided by KVIC/DIC and financing bank.",
    }


READINESS_ITEMS = [
    {"key": "business_info", "label": "Business concept, sector & proposed location defined"},
    {"key": "cost_estimation", "label": "Machinery, setup & initial working capital itemized"},
    {"key": "funding_prep", "label": "Own contribution & bank financing gap calculated"},
    {"key": "documents_ready", "label": "Identity, address & project quotation documents gathered"},
    {"key": "udyam_understood", "label": "Reviewed free official Udyam Registration steps"},
    {"key": "application_planned", "label": "Identified official portal (JanSamarth / PMEGP / CMEGP)"},
    {"key": "operating_assumptions", "label": "Reviewed monthly revenue, operating cost & break-even assumptions"},
]


def evaluate_business_readiness(completed_keys: List[str]) -> Dict[str, Any]:
    completed_set = set(completed_keys or [])
    completed = [i for i in READINESS_ITEMS if i["key"] in completed_set]
    missing = [i for i in READINESS_ITEMS if i["key"] not in completed_set]
    pct = int((len(completed) / len(READINESS_ITEMS)) * 100)
    return {
        "completed_items": completed,
        "missing_items": missing,
        "readiness_percentage": pct,
        "definition": "Proportion of preparation checklist items marked complete (not creditworthiness or loan approval probability).",
    }


def build_20_section_project_report(
    db: Session,
    project: BusinessProject,
    user_name: str,
    use_ai_narrative: bool = False,
) -> Dict[str, Any]:
    """Build 20-section Business Project Report with programmatic financial tables and PDF output."""
    expenses_list = [
        {"category": e.category, "item_name": e.item_name, "amount_inr": e.amount_inr, "is_working_capital": e.is_working_capital}
        for e in project.expenses
    ]
    cost_summary = calculate_project_cost(expenses_list, own_contribution_inr=project.own_contribution_inr)
    cash_flow = calculate_cash_flow(
        opening_balance_inr=project.own_contribution_inr,
        monthly_sales_inr=project.monthly_revenue_assumption_inr,
        other_monthly_income_inr=0.0,
        monthly_operating_expense_inr=project.monthly_operating_expense_inr,
        monthly_inventory_expense_inr=project.monthly_operating_expense_inr * 0.25,
        monthly_loan_emi_inr=0.0,
        months=6,
    )
    annual_rev = project.monthly_revenue_assumption_inr * 12
    annual_opex = project.monthly_operating_expense_inr * 12
    est_annual_surplus = annual_rev - annual_opex

    narrative_note = (
        f"{project.business_name} is a {'existing' if project.is_existing_business else 'proposed'} {project.category} venture "
        f"in {project.proposed_location}, offering {project.products_services}. {project.description}"
    )
    if use_ai_narrative:
        llm = generate_chat_completion(
            "Write a concise 3-sentence executive summary using ONLY the provided user business facts. Never invent numbers.",
            narrative_note,
            max_tokens=180,
        )
        if llm.get("ok"):
            narrative_note = llm["text"]

    sections = [
        {"number": 1, "heading": "1. Executive Summary", "text": narrative_note},
        {"number": 2, "heading": "2. Business Overview", "text": f"Entity: {project.business_name} | Sector: {project.category} | Location: {project.proposed_location}"},
        {"number": 3, "heading": "3. Promoter Background", "text": f"Prepared by: {user_name} (User-declared promoter details)."},
        {"number": 4, "heading": "4. Products and Services", "text": project.products_services},
        {"number": 5, "heading": "5. Market Assumptions", "text": "Market demand assumptions are entered by the applicant and have not been independently audited."},
        {"number": 6, "heading": "6. Operational Plan", "text": f"Operating from {project.proposed_location} with user-planned capacity."},
        {"number": 7, "heading": "7. Equipment and Infrastructure", "text": ", ".join(f"{e['item_name']} (INR {e['amount_inr']:,.0f})" for e in expenses_list if not e["is_working_capital"]) or "No equipment items added yet."},
        {"number": 8, "heading": "8. Project Cost", "text": f"Setup Cost: INR {cost_summary['total_setup_cost_inr']:,.2f} | Contingency: INR {cost_summary['contingency_inr']:,.2f} | Total Requirement: INR {cost_summary['total_funding_requirement_inr']:,.2f}"},
        {"number": 9, "heading": "9. Means of Finance", "text": f"Own Contribution: INR {cost_summary['user_own_contribution_inr']:,.2f} | Estimated Bank/Scheme Funding Gap: INR {cost_summary['estimated_funding_gap_inr']:,.2f}"},
        {"number": 10, "heading": "10. Working Capital", "text": f"Initial Working Capital Allocated: INR {cost_summary['initial_working_capital_inr']:,.2f}"},
        {"number": 11, "heading": "11. Revenue Assumptions", "text": f"User-assumed Monthly Revenue: INR {project.monthly_revenue_assumption_inr:,.2f} (Annualized: INR {annual_rev:,.2f})"},
        {"number": 12, "heading": "12. Operating Expenses", "text": f"User-assumed Monthly Operating Expense: INR {project.monthly_operating_expense_inr:,.2f} (Annualized: INR {annual_opex:,.2f})"},
        {"number": 13, "heading": "13. Profit and Loss Projection (Pre-Tax Estimate)", "text": f"Projected Annual Gross Surplus (Revenue - OpEx): INR {est_annual_surplus:,.2f}"},
        {"number": 14, "heading": "14. Cash Flow Projection (6 Months)", "text": f"Month 6 Projected Closing Balance: INR {cash_flow['projection'][-1]['closing_balance_inr']:,.2f}"},
        {"number": 15, "heading": "15. Break-even Analysis", "text": "Use the JanSeva Business Studio Break-Even Calculator to test unit pricing against fixed monthly costs."},
        {"number": 16, "heading": "16. Risks and Mitigation", "text": "Key risks include working capital delays and input price changes; maintain buffer funds and verify scheme timelines."},
        {"number": 17, "heading": "17. Document Checklist", "text": "Prepare identity/address proof, Udyam Registration (free on udyamregistration.gov.in), quotations, and DPR."},
        {"number": 18, "heading": "18. Relevant Government Scheme References", "text": f"Target Scheme Reference: {project.recommended_scheme_slug or 'pm-mudra-yojana / pmegp-kvic'} (Confirm on jansamarth.in / pmegp.msme.gov.in)."},
        {"number": 19, "heading": "19. Assumptions and Limitations", "text": "All financial numbers are programmatic calculations on user-entered assumptions. Not a certified CA report."},
        {"number": 20, "heading": "20. Applicant Review Declaration", "text": "Applicant must review and verify all entries before submitting any application to a bank or official portal."},
    ]

    pdf_filename = f"janseva_project_report_{project.id}.pdf"
    pdf_sections = [{"heading": s["heading"], "text": s["text"]} for s in sections]
    pdf_path = generate_pdf_report(
        report_filename=pdf_filename,
        title=f"Business Project Report - {project.business_name}",
        report_type="business_project_report",
        user_name=user_name,
        summary_sections=pdf_sections,
        sources=[
            {"title": "JanSamarth Official Credit Portal", "url": "https://www.jansamarth.in", "status": "VERIFIED"},
            {"title": "Udyam Registration Portal", "url": "https://udyamregistration.gov.in", "status": "VERIFIED"},
        ],
        language="en",
    )

    return {
        "sections": sections,
        "financial_summary": {
            "project_cost": cost_summary,
            "cash_flow_6m": cash_flow["projection"],
            "annual_revenue_assumption_inr": round(annual_rev, 2),
            "annual_opex_assumption_inr": round(annual_opex, 2),
        },
        "pdf_path": str(pdf_path),
    }
