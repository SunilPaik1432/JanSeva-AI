"""Standalone MCP stdio server entrypoint for JanSeva AI (local tools).

Run directly over stdio:
  python -m app.tools.mcp_stdio_server
"""

import os
from typing import Any

from app.db.session import Base, SessionLocal, engine
from app.models import BackgroundJob, GovernmentScheme, SchemeCategory, User
from app.security.auth import get_current_user, redact_sensitive_identifiers
from app.services import (
    business_suite,
    phase3_business,
    phase3_career_security,
    phase3_citizen,
    phase3_docs,
    phase3_knowledge,
)
from app.services.business_suite import (
    calculate_advanced_emi,
    calculate_break_even,
    calculate_working_capital,
)
from app.services.phase3_knowledge import ALL_INDIA_STATES_UTS, CITIZEN_SERVICES_DATA
from app.services.seed import seed_database
from app.services.v4_domains import (
    analyze_bank_statement_text,
    calculate_crop_budget_and_profit,
    calculate_rent_vs_buy_and_solar,
    run_safe_nl_analytics,
)
from app.services.v4_erp import get_erp_dashboard_summary
from app.services.v4_office_ai import (
    graph_rag_and_temporal_search,
    inspect_qr_payload_safety,
    sanitize_spreadsheet_cell,
)
from app.services.v5_services import (
    AGENT_CAPABILITY_REGISTRY,
    calculate_debt_prepayment_plan,
    calculate_fd_rd_compound,
    calculate_gst_breakdown,
    calculate_tax_regime_comparison,
    enqueue_background_job,
    eval_spreadsheet_formula,
    evaluate_spreadsheet_grid,
    run_background_job_bounded,
    validate_ai_claim,
)
from app.tools.mcp_tools import (
    mcp_server,
    tool_check_source_status,
    tool_compare_schemes,
    tool_create_document_checklist,
    tool_create_draft_application_record,
    tool_get_application_steps,
    tool_get_required_documents,
    tool_save_scheme,
)


def _authorize_user(user_email: str) -> User:
    if not user_email or not isinstance(user_email, str):
        raise ValueError("user_email is required for user-scoped operations")
    with SessionLocal() as db:
        user = get_current_user(token=os.getenv("JANSEVA_MCP_TOKEN"), db=db)
        if user.email.lower() != user_email.strip().lower():
            raise PermissionError(f"Unauthorized user: {user_email}")
        return user


@mcp_server.tool()
def get_required_documents(scheme_id: int) -> dict[str, Any]:
    """Get required documents for a scheme by integer scheme_id."""
    if scheme_id <= 0:
        raise ValueError("scheme_id must be a positive integer")
    with SessionLocal() as db:
        return tool_get_required_documents(db, scheme_id=scheme_id)


@mcp_server.tool()
def compare_schemes(scheme_ids: list[int]) -> list[dict[str, Any]]:
    """Compare 2 to 4 schemes side by side."""
    if not scheme_ids or len(scheme_ids) < 2 or len(scheme_ids) > 4:
        raise ValueError("Provide between 2 and 4 scheme_ids")
    with SessionLocal() as db:
        return tool_compare_schemes(db, scheme_ids=scheme_ids)


@mcp_server.tool()
def get_application_steps(scheme_id: int) -> dict[str, Any]:
    """Get source-grounded application steps for a scheme."""
    if scheme_id <= 0:
        raise ValueError("scheme_id must be a positive integer")
    with SessionLocal() as db:
        return tool_get_application_steps(db, scheme_id=scheme_id)


@mcp_server.tool()
def check_source_status(scheme_id: int | None = None) -> list[dict[str, Any]]:
    """Check verification and staleness status of scheme sources."""
    with SessionLocal() as db:
        return tool_check_source_status(db, scheme_id=scheme_id)


@mcp_server.tool()
def save_scheme_for_user(
    user_email: str, scheme_id: int, notes: str | None = None
) -> dict[str, Any]:
    """Save a scheme to an authorized user's workspace (user-scoped write)."""
    if scheme_id <= 0:
        raise ValueError("scheme_id must be a positive integer")
    user = _authorize_user(user_email)
    with SessionLocal() as db:
        return tool_save_scheme(db, user_id=user.id, scheme_id=scheme_id, notes=notes)


@mcp_server.tool()
def create_checklist_for_user(
    user_email: str, scheme_id: int, title: str | None = None
) -> dict[str, Any]:
    """Create a scheme-specific document checklist for an authorized user."""
    if scheme_id <= 0:
        raise ValueError("scheme_id must be a positive integer")
    user = _authorize_user(user_email)
    with SessionLocal() as db:
        return tool_create_document_checklist(
            db, user_id=user.id, scheme_id=scheme_id, title=title
        )


@mcp_server.tool()
def create_draft_application(
    user_email: str, scheme_id: int, notes: str | None = None
) -> dict[str, Any]:
    """Create a user-managed draft application tracker (never submits to govt portals)."""
    if scheme_id <= 0:
        raise ValueError("scheme_id must be a positive integer")
    user = _authorize_user(user_email)
    with SessionLocal() as db:
        return tool_create_draft_application_record(
            db, user_id=user.id, scheme_id=scheme_id, notes=notes
        )


@mcp_server.tool()
def list_scheme_categories() -> list[dict[str, Any]]:
    """List curated Indian scheme categories with scheme counts."""
    with SessionLocal() as db:
        cats = db.query(SchemeCategory).all()
        return [
            {
                "slug": c.slug,
                "name": c.name,
                "scheme_count": db.query(GovernmentScheme)
                .filter(GovernmentScheme.category_id == c.id)
                .count(),
            }
            for c in cats
        ]


@mcp_server.tool()
def list_states_directory(jurisdiction_type: str | None = None) -> list[dict[str, Any]]:
    """List All-India 28 States and 8 Union Territories portal directory."""
    if not jurisdiction_type:
        return ALL_INDIA_STATES_UTS
    jt = jurisdiction_type.strip().lower()
    return [s for s in ALL_INDIA_STATES_UTS if jt in s.get("type", "").lower()]


@mcp_server.tool()
def search_citizen_services(query: str = "") -> list[dict[str, Any]]:
    """Search informational citizen certificate and civic services directory."""
    q = query.strip().lower()
    if not q:
        return CITIZEN_SERVICES_DATA
    return [
        s
        for s in CITIZEN_SERVICES_DATA
        if q in s.get("name", "").lower() or q in s.get("category", "").lower()
    ]


@mcp_server.tool()
def calculate_crop_surplus(
    crop_name: str,
    area_acres: float,
    seed_cost_inr: float,
    fertilizer_cost_inr: float,
    irrigation_labor_cost_inr: float,
    expected_yield_quintals: float,
    user_assumed_price_per_quintal_inr: float,
) -> dict[str, Any]:
    """Deterministically compute farm cost, assumed revenue, and crop net surplus."""
    return calculate_crop_budget_and_profit(
        crop_name,
        area_acres,
        seed_cost_inr,
        fertilizer_cost_inr,
        irrigation_labor_cost_inr,
        expected_yield_quintals,
        user_assumed_price_per_quintal_inr,
    )


@mcp_server.tool()
def analyze_bank_statement_csv(raw_text: str) -> dict[str, Any]:
    """Categorize pasted CSV or plain-text bank ledger entries locally."""
    return analyze_bank_statement_text(raw_text)


@mcp_server.tool()
def compare_housing_rent_vs_buy(
    monthly_rent_inr: float = 18000,
    property_price_inr: float = 5500000,
    down_payment_inr: float = 1100000,
    annual_loan_rate_percent: float = 8.75,
    years: int = 20,
) -> dict[str, Any]:
    """Compare housing rent versus buy costs using explicit user assumptions."""
    return calculate_rent_vs_buy_and_solar(
        "rent_vs_buy",
        {
            "monthly_rent_inr": monthly_rent_inr,
            "property_price_inr": property_price_inr,
            "down_payment_inr": down_payment_inr,
            "loan_rate_pct": annual_loan_rate_percent,
            "years": years,
        },
    )


@mcp_server.tool()
def calculate_solar_rooftop_payback(
    system_kw: float = 3.0,
    system_cost_inr: float = 180000,
    tariff_per_kwh_inr: float = 8,
    monthly_units_kwh: float = 350,
) -> dict[str, Any]:
    """Estimate net investment and payback period for PM Surya Ghar rooftop solar."""
    return calculate_rent_vs_buy_and_solar(
        "solar_rooftop",
        {
            "solar_capacity_kw": system_kw,
            "system_cost_inr": system_cost_inr,
            "tariff_per_kwh_inr": tariff_per_kwh_inr,
            "monthly_units_kwh": monthly_units_kwh,
        },
    )


@mcp_server.tool()
def compare_income_tax_regimes(
    annual_gross_income_inr: float,
    deductions_80c_80d_inr: float = 0.0,
    hra_or_home_loan_deduction_inr: float = 0.0,
    is_salaried: bool = True,
) -> dict[str, Any]:
    """Compare Indian Old vs New Income Tax regimes deterministically with disclaimers."""
    return calculate_tax_regime_comparison(
        annual_gross_income_inr,
        deductions_80c_80d_inr,
        hra_or_home_loan_deduction_inr,
        is_salaried,
    )


@mcp_server.tool()
def compute_gst_invoice(
    amount_inr: float,
    gst_rate_percent: float = 18.0,
    is_inclusive: bool = False,
    is_interstate: bool = False,
) -> dict[str, Any]:
    """Calculate CGST/SGST or IGST breakdown with Decimal precision."""
    if amount_inr < 0 or not 0 <= gst_rate_percent <= 100:
        raise ValueError("Invalid GST amount or rate")
    return calculate_gst_breakdown(
        amount_inr, gst_rate_percent, is_inclusive, is_interstate
    )


@mcp_server.tool()
def estimate_deposit_maturity(
    calc_kind: str,
    principal_or_monthly_inr: float,
    annual_rate_percent: float,
    months: int,
) -> dict[str, Any]:
    """Calculate FD, RD, Simple Interest, or Compound Interest estimates."""
    if (
        calc_kind not in {"FD", "RD", "SIMPLE_INTEREST", "COMPOUND_INTEREST"}
        or not 1 <= months <= 600
    ):
        raise ValueError("Invalid deposit type or term")
    if not 0 <= annual_rate_percent <= 100 or principal_or_monthly_inr <= 0:
        raise ValueError("Invalid rate or amount")
    return calculate_fd_rd_compound(
        calc_kind, principal_or_monthly_inr, annual_rate_percent, months
    )


@mcp_server.tool()
def plan_debt_prepayment(
    outstanding_inr: float,
    annual_rate_percent: float,
    monthly_emi_inr: float,
    extra_monthly_inr: float = 0.0,
) -> dict[str, Any]:
    """Simulate accelerated debt payoff months and interest saved."""
    return calculate_debt_prepayment_plan(
        outstanding_inr, annual_rate_percent, monthly_emi_inr, extra_monthly_inr
    )


@mcp_server.tool()
def compute_loan_emi(
    principal_inr: float,
    annual_interest_rate_percent: float,
    tenure_months: int,
    subsidy_inr: float = 0.0,
) -> dict[str, Any]:
    """Compute reducing-balance monthly EMI and repayment schedule preview."""
    if not 1 <= tenure_months <= 600:
        raise ValueError("Loan term must be between 1 and 600 months")
    return calculate_advanced_emi(
        principal_inr, annual_interest_rate_percent, tenure_months, subsidy_inr
    )


@mcp_server.tool()
def compute_msme_working_capital(
    monthly_revenue_inr: float,
    monthly_operating_expense_inr: float,
    inventory_days: int = 45,
    receivable_days: int = 30,
    payable_days: int = 0,
) -> dict[str, Any]:
    """Estimate MSME working capital cycle requirement deterministically."""
    return calculate_working_capital(
        monthly_revenue_inr,
        monthly_operating_expense_inr,
        inventory_days,
        receivable_days,
        payable_days,
    )


@mcp_server.tool()
def compute_business_breakeven(
    fixed_monthly_cost_inr: float,
    variable_cost_per_unit_inr: float,
    selling_price_per_unit_inr: float,
    expected_monthly_units: int,
) -> dict[str, Any]:
    """Compute contribution margin and break-even units for a business plan."""
    return calculate_break_even(
        fixed_monthly_cost_inr,
        selling_price_per_unit_inr,
        variable_cost_per_unit_inr,
        expected_monthly_units,
    )


@mcp_server.tool()
def evaluate_safe_spreadsheet_formula(
    expression: str, grid: list[list[Any]]
) -> dict[str, Any]:
    """Evaluate safe arithmetic and SUM/AVG/MIN/MAX cell formulas without code execution."""
    return {
        "expression": expression,
        "result": eval_spreadsheet_formula(expression, grid),
    }


@mcp_server.tool()
def inspect_qr_link_safety(payload: str) -> dict[str, Any]:
    """Analyze scanned QR URL/text for URL shorteners, plain HTTP, or lookalike government domains."""
    return inspect_qr_payload_safety(payload)


@mcp_server.tool()
def search_graph_rag(query: str, jurisdiction: str | None = None) -> dict[str, Any]:
    """Execute GraphRAG neighborhood & temporal policy search over curated records."""
    with SessionLocal() as db:
        return graph_rag_and_temporal_search(db, query, jurisdiction)


@mcp_server.tool()
def validate_factual_claim(claim_text: str) -> dict[str, Any]:
    """Verify a factual government-scheme claim against stored official excerpts."""
    with SessionLocal() as db:
        return validate_ai_claim(claim_text, db)


@mcp_server.tool()
def run_readonly_analytics(question: str, user_email: str) -> dict[str, Any]:
    """Run allowlisted read-only ORM analytics counts without exposing PII or DDL."""
    with SessionLocal() as db:
        return run_safe_nl_analytics(db, _authorize_user(user_email), question)


@mcp_server.tool()
def list_specialized_agents() -> list[dict[str, Any]]:
    """List JanSeva AI's 25 distinct specialized agent capabilities."""
    return AGENT_CAPABILITY_REGISTRY


@mcp_server.tool()
def get_user_erp_summary(user_email: str) -> dict[str, Any]:
    """Get inventory, POS sales, receivables/payables, payroll & assets for an authorized user."""
    user = _authorize_user(user_email)
    with SessionLocal() as db:
        return get_erp_dashboard_summary(db, user)


@mcp_server.tool()
def enqueue_user_job(
    user_email: str, job_type: str, payload: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Queue and run a persistent local background job for an authorized user."""
    user = _authorize_user(user_email)
    with SessionLocal() as db:
        if job_type not in {
            "VERIFY_CATALOG_INTEGRITY",
            "EVAL_250_BATCH",
            "GENERIC_TASK",
        }:
            raise ValueError("Unsupported job type")
        if job_type == "EVAL_250_BATCH":
            from app.security.auth import require_admin

            require_admin(db.merge(user))
        job = enqueue_background_job(db, user.id, job_type, payload or {})
        job = run_background_job_bounded(db, job)
        return {
            "job_uuid": job.job_uuid,
            "status": job.status,
            "result": job.result_summary,
        }


@mcp_server.tool()
def get_user_job_status(user_email: str, job_uuid: str) -> dict[str, Any]:
    """Inspect persistent status of a user-owned background job."""
    user = _authorize_user(user_email)
    with SessionLocal() as db:
        job = (
            db.query(BackgroundJob)
            .filter(
                BackgroundJob.job_uuid == job_uuid, BackgroundJob.user_id == user.id
            )
            .first()
        )
        if not job:
            return {"error": "Job not found"}
        return {
            "job_uuid": job.job_uuid,
            "job_type": job.job_type,
            "status": job.status,
            "result": job.result_summary,
        }


for function, description in [
    (
        business_suite.calculate_project_cost,
        "Estimate project costs and funding gap from expenses in INR.",
    ),
    (business_suite.calculate_cash_flow, "Project six or twelve months of cash flows."),
    (
        business_suite.evaluate_business_readiness,
        "Identify missing business preparation steps.",
    ),
    (
        phase3_business.analyze_business_feasibility,
        "Assess capital and operating feasibility.",
    ),
    (
        phase3_career_security.build_resume_and_cover_letter,
        "Draft a resume and application letter locally.",
    ),
    (
        phase3_career_security.build_interview_practice,
        "Prepare interview questions for a target role.",
    ),
    (
        phase3_career_security.build_rti_draft,
        "Draft a Right to Information request without submitting it.",
    ),
    (
        phase3_citizen.estimate_application_costs,
        "Estimate application costs for selected scheme slugs.",
    ),
    (
        phase3_docs.compare_text_documents,
        "Compare two document texts and highlight changes.",
    ),
    (redact_sensitive_identifiers, "Mask common personal identifiers in text."),
    (sanitize_spreadsheet_cell, "Escape a cell for safer spreadsheet export."),
    (
        evaluate_spreadsheet_grid,
        "Evaluate a full spreadsheet grid with local arithmetic formulas.",
    ),
]:
    mcp_server.tool(description=description)(function)


@mcp_server.tool()
def scheme_conflicts(scheme_ids: list[int]) -> dict[str, Any]:
    """Review possible dependencies and conflicts before combining benefits."""
    with SessionLocal() as db:
        return phase3_knowledge.analyze_scheme_dependencies_and_conflicts(
            db, scheme_ids
        )


@mcp_server.tool()
def explore_public_entities(
    query: str, entity_type: str | None = None
) -> dict[str, Any]:
    """Find related public schemes and entities in the knowledge graph."""
    with SessionLocal() as db:
        return phase3_knowledge.query_knowledge_graph(db, query, entity_type)


@mcp_server.tool()
def life_event_services(event_key: str) -> dict[str, Any]:
    """Find services and documents relevant to a life event."""
    with SessionLocal() as db:
        return phase3_citizen.get_life_event_recommendations(db, event_key)


@mcp_server.tool()
def application_readiness(user_email: str, scheme_slug: str) -> dict[str, Any]:
    """Review application readiness for the authenticated account."""
    from app.services.phase3_ai import review_application_readiness

    with SessionLocal() as db:
        return review_application_readiness(
            db, db.merge(_authorize_user(user_email)), scheme_slug
        )


def list_registered_mcp_tools() -> list[dict[str, Any]]:
    """Return metadata of all MCP tools registered on mcp_server."""
    tools = (
        mcp_server._tool_manager.list_tools()
        if hasattr(mcp_server, "_tool_manager")
        else []
    )
    return [
        {
            "name": t.name,
            "description": (t.description or "").strip(),
            "parameters": getattr(t, "parameters", {}),
        }
        for t in tools
    ]


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_database(db, compute_embeddings=False)
    mcp_server.run(transport="stdio")
