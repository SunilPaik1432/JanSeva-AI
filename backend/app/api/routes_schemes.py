import time
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models import (
    AssessmentAnswer,
    EligibilityAssessment,
    GovernmentScheme,
    SavedScheme,
    SchemeCategory,
    SchemeComparison,
    User,
)
from app.schemas.all import (
    EligibilityEvaluateRequest,
    EmiCalculatorRequest,
    SchemeCompareRequest,
)
from app.security.auth import get_current_user, get_optional_user
from app.services.eligibility import evaluate_all_schemes

router = APIRouter(tags=["schemes-eligibility-loans"])


def _serialize_scheme_card(s: GovernmentScheme, saved_ids: Optional[set] = None) -> Dict[str, Any]:
    return {
        "id": s.id,
        "slug": s.slug,
        "official_name": s.official_name,
        "short_name": s.short_name,
        "category": {
            "id": s.category.id,
            "slug": s.category.slug,
            "name": s.category.name,
            "name_hi": s.category.name_hi,
            "name_mr": s.category.name_mr,
        } if s.category else None,
        "jurisdiction": s.jurisdiction,
        "state_name": s.state_name,
        "responsible_authority": s.responsible_authority,
        "short_description": s.short_description,
        "intended_beneficiaries": s.intended_beneficiaries,
        "benefit_summary": s.benefit_summary,
        "financial_limit_display": s.financial_limit_display,
        "is_loan_scheme": s.is_loan_scheme,
        "is_subsidy_scheme": s.is_subsidy_scheme,
        "verification_status": s.verification_status,
        "last_verified_at": s.last_verified_at.isoformat() if s.last_verified_at else None,
        "official_application_url": s.official_application_url,
        "official_info_url": s.official_info_url,
        "translations": s.translations or {},
        "is_saved": (s.id in saved_ids) if saved_ids is not None else False,
    }


def _serialize_scheme_detail(s: GovernmentScheme, saved_ids: Optional[set] = None) -> Dict[str, Any]:
    base = _serialize_scheme_card(s, saved_ids=saved_ids)
    base.update({
        "detailed_description": s.detailed_description,
        "exclusions": s.exclusions or [],
        "uncertainty_notes": s.uncertainty_notes,
        "faqs": s.faqs or [],
        "sources": [
            {
                "id": src.id,
                "source_title": src.source_title,
                "source_url": src.source_url,
                "authority": src.authority,
                "supported_fields": src.supported_fields,
                "excerpt": src.excerpt,
                "retrieved_at": src.retrieved_at.isoformat() if src.retrieved_at else None,
                "verification_status": src.verification_status,
                "is_stale": src.is_stale,
                "review_notes": src.review_notes,
            }
            for src in s.sources
        ],
        "eligibility_rules": [
            {
                "id": r.id,
                "rule_key": r.rule_key,
                "attribute_name": r.attribute_name,
                "operator": r.operator,
                "expected_value": r.expected_value,
                "description": r.description,
                "is_mandatory": r.is_mandatory,
                "is_verified": r.is_verified,
            }
            for r in s.eligibility_rules
        ],
        "required_documents": [
            {
                "id": d.id,
                "document_name": d.document_name,
                "category": d.category,
                "is_mandatory": d.is_mandatory,
                "notes": d.notes,
                "is_sensitive_identifier": d.is_sensitive_identifier,
            }
            for d in s.required_documents
        ],
        "benefits": [
            {
                "id": b.id,
                "title": b.title,
                "benefit_type": b.benefit_type,
                "amount_or_limit": b.amount_or_limit,
                "details": b.details,
                "is_verified": b.is_verified,
            }
            for b in s.benefits
        ],
        "application_steps": [
            {
                "id": st.id,
                "step_number": st.step_number,
                "title": st.title,
                "description": st.description,
                "portal_url": st.portal_url,
            }
            for st in sorted(s.application_steps, key=lambda x: x.step_number)
        ],
    })
    return base


@router.get("/api/schemes/categories")
def list_categories(db: Session = Depends(get_db)):
    cats = db.query(SchemeCategory).all()
    return [
        {
            "id": c.id,
            "slug": c.slug,
            "name": c.name,
            "name_hi": c.name_hi,
            "name_mr": c.name_mr,
            "description": c.description,
            "icon_name": c.icon_name,
        }
        for c in cats
    ]


@router.get("/api/schemes")
@router.get("/api/schemes/search")
def search_schemes(
    q: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    jurisdiction: Optional[str] = Query(default=None),
    state: Optional[str] = Query(default=None),
    beneficiary: Optional[str] = Query(default=None),
    verification_status: Optional[str] = Query(default=None),
    loan_only: Optional[bool] = Query(default=None),
    sort: str = Query(default="relevance"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=12, ge=1, le=50),
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    start = time.perf_counter()
    query = db.query(GovernmentScheme).filter(GovernmentScheme.is_active.is_(True))

    if category:
        cat = db.query(SchemeCategory).filter(SchemeCategory.slug == category).first()
        if cat:
            query = query.filter(GovernmentScheme.category_id == cat.id)
    if jurisdiction:
        query = query.filter(GovernmentScheme.jurisdiction == jurisdiction.lower())
    if state:
        query = query.filter(
            (GovernmentScheme.state_name.ilike(f"%{state}%")) | (GovernmentScheme.jurisdiction == "central")
        )
    if verification_status:
        query = query.filter(GovernmentScheme.verification_status == verification_status.upper())
    if loan_only:
        query = query.filter(GovernmentScheme.is_loan_scheme.is_(True))

    all_schemes = query.all()

    if q and q.strip():
        terms = [t.lower() for t in q.strip().split() if len(t) > 1]
        filtered = []
        for s in all_schemes:
            hay = (
                f"{s.official_name} {s.short_name} {s.short_description} {s.benefit_summary} "
                f"{s.responsible_authority} {' '.join(s.intended_beneficiaries or [])}"
            ).lower()
            if all(t in hay for t in terms) or any(t in s.short_name.lower() for t in terms):
                filtered.append(s)
        all_schemes = filtered

    if beneficiary and beneficiary.strip():
        b_term = beneficiary.strip().lower()
        all_schemes = [
            s for s in all_schemes
            if any(b_term in b.lower() for b in (s.intended_beneficiaries or []))
            or b_term in s.short_description.lower()
        ]

    if sort == "name":
        all_schemes.sort(key=lambda s: s.short_name)
    elif sort == "verified_first":
        order = {"VERIFIED": 0, "PARTIALLY_VERIFIED": 1, "UNVERIFIED": 2, "STALE": 3}
        all_schemes.sort(key=lambda s: (order.get(s.verification_status, 4), s.short_name))

    total = len(all_schemes)
    start_idx = (page - 1) * page_size
    paged = all_schemes[start_idx : start_idx + page_size]

    saved_ids: Optional[set] = None
    if user:
        saved_ids = {sv.scheme_id for sv in db.query(SavedScheme).filter(SavedScheme.user_id == user.id).all()}

    latency_ms = int((time.perf_counter() - start) * 1000)
    return {
        "items": [_serialize_scheme_card(s, saved_ids) for s in paged],
        "total": total,
        "page": page,
        "page_size": page_size,
        "latency_ms": latency_ms,
    }


@router.post("/api/schemes/compare")
def compare_schemes(
    payload: SchemeCompareRequest,
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    schemes = db.query(GovernmentScheme).filter(GovernmentScheme.id.in_(payload.scheme_ids)).all()
    if len(schemes) < 2:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Select at least 2 valid schemes to compare")

    if user:
        db.add(SchemeComparison(user_id=user.id, title=payload.title or "Scheme Comparison", scheme_ids=payload.scheme_ids))
        db.commit()

    return {
        "schemes": [_serialize_scheme_detail(s) for s in schemes],
    }


@router.get("/api/schemes/{identifier}")
def get_scheme_detail(
    identifier: str,
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    scheme = None
    if identifier.isdigit():
        scheme = db.query(GovernmentScheme).filter(GovernmentScheme.id == int(identifier)).first()
    if not scheme:
        scheme = db.query(GovernmentScheme).filter(GovernmentScheme.slug == identifier).first()
    if not scheme:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scheme not found")

    saved_ids: Optional[set] = None
    if user:
        saved_ids = {sv.scheme_id for sv in db.query(SavedScheme).filter(SavedScheme.user_id == user.id).all()}
    return _serialize_scheme_detail(scheme, saved_ids)


@router.get("/api/schemes/{scheme_id}/sources")
def get_scheme_sources(scheme_id: int, db: Session = Depends(get_db)):
    scheme = db.query(GovernmentScheme).filter(GovernmentScheme.id == scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scheme not found")
    return {
        "scheme_id": scheme.id,
        "official_name": scheme.official_name,
        "verification_status": scheme.verification_status,
        "sources": [
            {
                "id": src.id,
                "source_title": src.source_title,
                "source_url": src.source_url,
                "authority": src.authority,
                "supported_fields": src.supported_fields,
                "excerpt": src.excerpt,
                "retrieved_at": src.retrieved_at.isoformat() if src.retrieved_at else None,
                "verification_status": src.verification_status,
                "is_stale": src.is_stale,
                "review_notes": src.review_notes,
            }
            for src in scheme.sources
        ],
    }


@router.post("/api/eligibility/evaluate")
def evaluate_eligibility(
    payload: EligibilityEvaluateRequest,
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    start = time.perf_counter()
    results = evaluate_all_schemes(db, payload.profile, scheme_ids=payload.scheme_ids)
    likely_cnt = sum(1 for r in results if r["status"] == "LIKELY_ELIGIBLE")
    pot_cnt = sum(1 for r in results if r["status"] == "POTENTIALLY_ELIGIBLE")

    assessment_id = None
    if user and payload.save_assessment:
        rec = EligibilityAssessment(
            user_id=user.id,
            title=payload.title or "Eligibility Screening",
            profile_snapshot=payload.profile,
            results_summary=results,
            likely_eligible_count=likely_cnt,
            potentially_eligible_count=pot_cnt,
        )
        db.add(rec)
        db.flush()
        for k, v in payload.profile.items():
            db.add(AssessmentAnswer(assessment_id=rec.id, question_key=str(k), answer_value=v))
        db.commit()
        assessment_id = rec.id

    latency_ms = int((time.perf_counter() - start) * 1000)
    return {
        "assessment_id": assessment_id,
        "likely_eligible_count": likely_cnt,
        "potentially_eligible_count": pot_cnt,
        "total_evaluated": len(results),
        "latency_ms": latency_ms,
        "results": results,
        "disclaimer": "Screening results reflect deterministic rule matching only and are NOT government approval.",
    }


@router.get("/api/eligibility/assessments")
def list_assessments(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(EligibilityAssessment)
        .filter(EligibilityAssessment.user_id == user.id)
        .order_by(EligibilityAssessment.created_at.desc())
        .limit(25)
        .all()
    )
    return [
        {
            "id": a.id,
            "title": a.title,
            "profile_snapshot": a.profile_snapshot,
            "likely_eligible_count": a.likely_eligible_count,
            "potentially_eligible_count": a.potentially_eligible_count,
            "results_summary": a.results_summary,
            "created_at": a.created_at.isoformat(),
        }
        for a in rows
    ]


@router.post("/api/loans/emi-calculator")
def calculate_loan_emi(payload: EmiCalculatorRequest):
    """Deterministic EMI & subsidy breakdown estimator. User supplies interest rate."""
    net_principal = max(0.0, payload.principal_inr - payload.subsidy_inr)
    n = payload.tenure_months
    r_annual = payload.annual_interest_rate_percent
    r_monthly = (r_annual / 12.0) / 100.0

    if net_principal == 0:
        emi = 0.0
    elif r_monthly == 0:
        emi = net_principal / n
    else:
        factor = (1 + r_monthly) ** n
        emi = net_principal * r_monthly * factor / (factor - 1)

    total_payment = emi * n
    total_interest = max(0.0, total_payment - net_principal)

    return {
        "gross_project_or_loan_inr": round(payload.principal_inr, 2),
        "assumed_subsidy_inr": round(payload.subsidy_inr, 2),
        "net_financed_principal_inr": round(net_principal, 2),
        "user_supplied_annual_rate_percent": r_annual,
        "tenure_months": n,
        "estimated_monthly_emi_inr": round(emi, 2),
        "estimated_total_interest_inr": round(total_interest, 2),
        "estimated_total_repayment_inr": round(total_payment, 2),
        "formula": "EMI = P * r * (1+r)^n / ((1+r)^n - 1), where P = max(0, Principal - Subsidy), r = annual_rate / 1200",
        "disclaimer": "Estimate only based on user-supplied interest rate and subsidy inputs. Banks determine actual interest rates, margin money lock-in, and loan sanction.",
    }
