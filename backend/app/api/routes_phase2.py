"""Phase 2 API routes: Family, Journeys, Calendar, Offices, Live Research, Forms, Grievance, Business Studio, PDF Tools, Feedback."""
import io
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel, Field
from app.schemas.all import SUPPORTED_LANGUAGE_PATTERN
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.db.session import get_db
from app.models import (
    BackgroundJob,
    BusinessExpense,
    BusinessProject,
    CalendarEvent,
    CitizenJourney,
    DocumentBundle,
    DocumentChecklist,
    DocumentValidationResult,
    FamilyProfile,
    FormDraft,
    GovernmentOffice,
    GovernmentScheme,
    JourneyStep,
    Notification,
    ProjectReportDraft,
    ResearchFinding,
    ResearchSession,
    ResearchSource,
    SchemeSource,
    UploadedDocument,
    User,
    UserFeedback,
)
from app.security.auth import get_current_user, get_optional_user, log_audit_event
from app.security.rate_limit import enforce_rate_limit
from app.services.business_suite import (
    build_20_section_project_report,
    calculate_advanced_emi,
    calculate_break_even,
    calculate_cash_flow,
    calculate_project_cost,
    calculate_working_capital,
    cash_flow_to_csv,
    estimate_verified_subsidy,
    evaluate_business_readiness,
)
from app.services.document_intel import (
    classify_and_validate_document,
    get_ocr_capabilities,
    read_stored_document_bytes,
)
from app.services.document_tools import (
    build_application_bundle_zip,
    images_to_pdf_bytes,
    inspect_pdf_bytes,
    merge_pdf_bytes_list,
    split_or_reorder_pdf,
)
from app.services.eligibility import evaluate_all_schemes
from app.services.live_research import fetch_official_url_safely
from app.services.phase2_services import build_form_assistant_draft, generate_grievance_letter_draft

router = APIRouter(tags=["phase2-ecosystem"])
settings = get_settings()

JOURNEY_STAGE_TEMPLATES = [
    (1, "Discover Relevant Scheme", "Search and review scheme overview and official portal."),
    (2, "Review Official Eligibility", "Check verified eligibility criteria and exclusions."),
    (3, "Complete Preliminary Screening", "Run the deterministic eligibility wizard."),
    (4, "Identify Missing Information", "Confirm any unknown or pending profile attributes."),
    (5, "Prepare Required Documents", "Build and complete your scheme document checklist."),
    (6, "Review Official Instructions", "Read step-by-step official portal submission guidance."),
    (7, "Visit Official Portal", "Proceed to the verified .gov.in portal to apply manually."),
    (8, "Record Application Reference", "Save your official portal reference number locally."),
    (9, "Track User-Reported Progress", "Update status manually as authority processing progresses."),
    (10, "Record Final Authority Decision", "Log final approval or feedback manually."),
]


# --- SCHEMAS ---

class FamilyProfileCreate(BaseModel):
    display_name: str = Field(min_length=2, max_length=120)
    relationship_label: str = Field(min_length=2, max_length=60)
    age: Optional[int] = Field(default=None, ge=0, le=110)
    age_range: Optional[str] = None
    gender: Optional[str] = None
    social_category: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    residence_type: Optional[str] = None
    occupation: Optional[str] = None
    is_student: bool = False
    is_farmer: bool = False
    owns_business: bool = False
    enterprise_type: Optional[str] = None
    annual_income_inr: Optional[int] = Field(default=None, ge=0)
    is_taxpayer: Optional[bool] = None
    has_landholding: Optional[bool] = None
    disability_status: bool = False
    permission_confirmed: bool


class JourneyCreate(BaseModel):
    scheme_id: Optional[int] = None
    family_profile_id: Optional[int] = None
    title: Optional[str] = None
    notes: Optional[str] = None


class JourneyStepUpdate(BaseModel):
    status: str = Field(pattern="^(PENDING|IN_PROGRESS|COMPLETED)$")
    notes: Optional[str] = None


class CalendarEventCreate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    event_date: str = Field(min_length=8, max_length=30)
    deadline_type: str = Field(
        default="USER_CREATED_REMINDER",
        pattern="^(OFFICIAL_VERIFIED_DEADLINE|USER_CREATED_REMINDER|UNVERIFIED_DATE|NO_PUBLISHED_DEADLINE)$",
    )
    scheme_id: Optional[int] = None
    category: str = "reminder"
    description: Optional[str] = None


class LiveResearchRequest(BaseModel):
    query: str = Field(min_length=2, max_length=400)
    official_url: Optional[str] = None
    title: Optional[str] = None


class FormDraftCreate(BaseModel):
    scheme_id: Optional[int] = None
    document_id: Optional[int] = None
    title: Optional[str] = None


class FormDraftConfirm(BaseModel):
    fields_json: List[Dict[str, Any]]
    user_reviewed: bool = True


class GrievanceRequest(BaseModel):
    draft_type: str = Field(min_length=2, max_length=80)
    language: str = Field(default="en", pattern=SUPPORTED_LANGUAGE_PATTERN)
    authority_name: str = Field(min_length=2, max_length=200)
    scheme_name: str = Field(min_length=2, max_length=200)
    reference_number: Optional[str] = None
    facts: str = Field(min_length=5, max_length=2000)
    use_ai: bool = False


class AdvancedEmiRequest(BaseModel):
    principal_inr: float = Field(gt=0, le=100_000_000)
    annual_interest_rate_percent: float = Field(ge=0, le=60)
    tenure_months: int = Field(ge=1, le=360)
    subsidy_inr: float = Field(default=0, ge=0)
    monthly_prepayment_inr: float = Field(default=0, ge=0)


class WorkingCapitalRequest(BaseModel):
    monthly_revenue_inr: float = Field(ge=0)
    monthly_operating_expense_inr: float = Field(ge=0)
    inventory_days: int = Field(ge=0, le=365)
    receivable_days: int = Field(ge=0, le=365)
    payable_days: int = Field(ge=0, le=365)
    existing_funds_inr: float = Field(default=0, ge=0)
    safety_buffer_percent: float = Field(default=10, ge=0, le=100)


class BreakEvenRequest(BaseModel):
    fixed_monthly_cost_inr: float = Field(ge=0)
    selling_price_per_unit_inr: float = Field(ge=0)
    variable_cost_per_unit_inr: float = Field(ge=0)
    expected_monthly_units: float = Field(ge=0)


class CashFlowRequest(BaseModel):
    opening_balance_inr: float
    monthly_sales_inr: float = Field(ge=0)
    other_monthly_income_inr: float = Field(default=0, ge=0)
    monthly_operating_expense_inr: float = Field(ge=0)
    monthly_inventory_expense_inr: float = Field(default=0, ge=0)
    monthly_loan_emi_inr: float = Field(default=0, ge=0)
    initial_capex_inr: float = Field(default=0, ge=0)
    months: int = Field(default=12)


class SubsidyEstimateRequest(BaseModel):
    scheme_slug: str
    project_cost_inr: float = Field(gt=0)
    area_type: str = Field(default="urban", pattern="^(urban|rural)$")
    social_category: str = "general"
    sector: str = Field(default="manufacturing", pattern="^(manufacturing|service)$")


class BusinessProjectCreate(BaseModel):
    business_name: str = Field(min_length=2, max_length=200)
    category: str = Field(min_length=2, max_length=80)
    proposed_location: str = Field(min_length=2, max_length=160)
    description: str = Field(min_length=5, max_length=2000)
    products_services: str = Field(min_length=2, max_length=500)
    is_existing_business: bool = False
    own_contribution_inr: float = Field(default=0, ge=0)
    monthly_revenue_assumption_inr: float = Field(default=0, ge=0)
    monthly_operating_expense_inr: float = Field(default=0, ge=0)
    recommended_scheme_slug: Optional[str] = "pmegp-kvic"
    expenses: List[Dict[str, Any]] = Field(default_factory=list)
    readiness_completed_keys: List[str] = Field(default_factory=list)


class FeedbackCreate(BaseModel):
    category: str = Field(min_length=2, max_length=80)
    related_record: Optional[str] = None
    description: str = Field(min_length=5, max_length=2000)


class BundleCreateRequest(BaseModel):
    scheme_id: Optional[int] = None
    checklist_id: Optional[int] = None
    title: str = Field(min_length=2, max_length=200)
    document_ids: List[int] = Field(min_length=1)


# --- 1. RECOMMENDATIONS & MY POTENTIAL BENEFITS ---

@router.get("/api/benefits")
@router.get("/api/recommendations")
def get_potential_benefits(
    family_profile_id: Optional[int] = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile_dict: Dict[str, Any] = {}
    profile_label = "Self Profile"
    if family_profile_id:
        fp = db.query(FamilyProfile).filter(FamilyProfile.id == family_profile_id, FamilyProfile.user_id == user.id).first()
        if not fp:
            raise HTTPException(status_code=404, detail="Family profile not found")
        profile_label = f"{fp.display_name} ({fp.relationship_label})"
        profile_dict = {
            "age": fp.age,
            "gender": fp.gender,
            "state": fp.state,
            "residence_type": fp.residence_type,
            "is_student": fp.is_student,
            "is_farmer": fp.is_farmer,
            "owns_business": fp.owns_business,
            "enterprise_type": fp.enterprise_type,
            "annual_income_inr": fp.annual_income_inr,
            "is_taxpayer": fp.is_taxpayer,
            "has_landholding": fp.has_landholding,
            "disability_status": fp.disability_status,
        }
    elif user.profile:
        p = user.profile
        profile_dict = {
            "age": p.age,
            "gender": p.gender,
            "state": p.state,
            "residence_type": p.residence_type,
            "is_student": p.is_student,
            "is_farmer": p.is_farmer,
            "owns_business": p.owns_business,
            "enterprise_type": p.enterprise_type,
            "annual_income_inr": p.annual_income_inr,
            "is_taxpayer": p.is_taxpayer,
            "has_landholding": p.has_landholding,
            "disability_status": p.disability_status,
        }

    evals = evaluate_all_schemes(db, profile_dict)
    relevant = [e for e in evals if e["status"] in ("LIKELY_ELIGIBLE", "POTENTIALLY_ELIGIBLE", "INSUFFICIENT_INFORMATION")]
    needs_verification = [e for e in evals if e["status"] == "MANUAL_VERIFICATION_REQUIRED"]
    return {
        "active_profile_label": profile_label,
        "potential_benefits": relevant,
        "requires_verification": needs_verification,
        "note": "Individual benefits are displayed separately without inventing aggregate totals or approval probabilities.",
    }


# --- 2. FAMILY PROFILES ---

@router.get("/api/family")
def list_family_profiles(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(FamilyProfile).filter(FamilyProfile.user_id == user.id).order_by(FamilyProfile.id.asc()).all()
    return [
        {
            "id": fp.id,
            "display_name": fp.display_name,
            "relationship_label": fp.relationship_label,
            "age": fp.age,
            "gender": fp.gender,
            "state": fp.state,
            "district": fp.district,
            "residence_type": fp.residence_type,
            "is_student": fp.is_student,
            "is_farmer": fp.is_farmer,
            "owns_business": fp.owns_business,
            "enterprise_type": fp.enterprise_type,
            "annual_income_inr": fp.annual_income_inr,
            "is_active_profile": fp.is_active_profile,
        }
        for fp in rows
    ]


@router.post("/api/family", status_code=status.HTTP_201_CREATED)
def create_family_profile(payload: FamilyProfileCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not payload.permission_confirmed:
        raise HTTPException(status_code=400, detail="Please confirm permission to store another household member's profile.")
    fp = FamilyProfile(user_id=user.id, **payload.model_dump())
    db.add(fp)
    db.commit()
    db.refresh(fp)
    return {"id": fp.id, "display_name": fp.display_name}


@router.post("/api/family/{profile_id}/activate")
def activate_family_profile(profile_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(FamilyProfile).filter(FamilyProfile.user_id == user.id).all()
    target = next((r for r in rows if r.id == profile_id), None)
    if not target:
        raise HTTPException(status_code=404, detail="Family profile not found")
    for r in rows:
        r.is_active_profile = (r.id == profile_id)
    db.commit()
    return {"active_id": profile_id, "display_name": target.display_name}


@router.delete("/api/family/{profile_id}")
def delete_family_profile(profile_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    fp = db.query(FamilyProfile).filter(FamilyProfile.id == profile_id, FamilyProfile.user_id == user.id).first()
    if not fp:
        raise HTTPException(status_code=404, detail="Family profile not found")
    db.delete(fp)
    db.commit()
    return {"status": "deleted"}


# --- 3. LOCATIONS & GOVERNMENT OFFICES ---

@router.get("/api/locations")
def list_locations():
    return {
        "states": [
            {"name": "Maharashtra", "districts": ["Pune", "Mumbai", "Nagpur", "Nashik", "Chhatrapati Sambhajinagar", "Kolhapur", "Statewide"]},
            {"name": "Karnataka", "districts": ["Statewide Directory"]},
            {"name": "Gujarat", "districts": ["Statewide Directory"]},
            {"name": "Uttar Pradesh", "districts": ["Statewide Directory"]},
            {"name": "All India (Central)", "districts": ["Central"]},
        ],
        "note": "District-specific benefits are never invented; state and central official portals are provided where district data is unavailable.",
    }


@router.get("/api/offices")
def list_offices(state: Optional[str] = None, category: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(GovernmentOffice)
    if state:
        q = q.filter((GovernmentOffice.state.ilike(f"%{state}%")) | (GovernmentOffice.state == "All India"))
    if category:
        q = q.filter(GovernmentOffice.service_category.ilike(f"%{category}%"))
    rows = q.all()
    return [
        {
            "id": o.id,
            "name": o.name,
            "service_category": o.service_category,
            "state": o.state,
            "district": o.district,
            "address": o.address,
            "contact_number": o.contact_number,
            "official_website": o.official_website,
            "source_url": o.source_url,
            "verification_status": o.verification_status,
            "last_verified_at": o.last_verified_at.isoformat(),
        }
        for o in rows
    ]


# --- 4. CITIZEN JOURNEY PLANNER ---

@router.get("/api/journeys")
def list_journeys(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(CitizenJourney).filter(CitizenJourney.user_id == user.id).order_by(CitizenJourney.updated_at.desc()).all()
    return [
        {
            "id": j.id,
            "title": j.title,
            "scheme_id": j.scheme_id,
            "scheme_name": j.scheme.short_name if j.scheme else None,
            "current_stage": j.current_stage,
            "notes": j.notes,
            "steps": [
                {
                    "id": st.id,
                    "stage_number": st.stage_number,
                    "title": st.title,
                    "description": st.description,
                    "status": st.status,
                    "notes": st.notes,
                }
                for st in sorted(j.steps, key=lambda x: x.stage_number)
            ],
        }
        for j in rows
    ]


@router.post("/api/journeys", status_code=status.HTTP_201_CREATED)
def create_journey(payload: JourneyCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    scheme = None
    if payload.scheme_id:
        scheme = db.query(GovernmentScheme).filter(GovernmentScheme.id == payload.scheme_id).first()
    title = payload.title or (f"{scheme.short_name} Preparation Journey" if scheme else "My JanSeva Journey")
    j = CitizenJourney(
        user_id=user.id,
        scheme_id=payload.scheme_id,
        family_profile_id=payload.family_profile_id,
        title=title,
        notes=payload.notes,
    )
    db.add(j)
    db.flush()
    for num, st_title, st_desc in JOURNEY_STAGE_TEMPLATES:
        db.add(
            JourneyStep(
                journey_id=j.id,
                stage_number=num,
                title=st_title,
                description=st_desc,
                status="COMPLETED" if num == 1 and scheme else "PENDING",
            )
        )
    db.commit()
    db.refresh(j)
    return {"id": j.id, "title": j.title}


@router.patch("/api/journeys/{journey_id}/steps/{step_id}")
def update_journey_step(
    journey_id: int,
    step_id: int,
    payload: JourneyStepUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    j = db.query(CitizenJourney).filter(CitizenJourney.id == journey_id, CitizenJourney.user_id == user.id).first()
    if not j:
        raise HTTPException(status_code=404, detail="Journey not found")
    step = db.query(JourneyStep).filter(JourneyStep.id == step_id, JourneyStep.journey_id == j.id).first()
    if not step:
        raise HTTPException(status_code=404, detail="Journey step not found")
    step.status = payload.status
    if payload.notes is not None:
        step.notes = payload.notes
    if payload.status == "COMPLETED":
        step.completed_at = datetime.now(timezone.utc)
        j.current_stage = min(10, max(j.current_stage, step.stage_number + 1))
    db.commit()
    return {"id": step.id, "status": step.status, "current_stage": j.current_stage}


# --- 5. CALENDAR & ICS EXPORT ---

@router.get("/api/calendar")
def list_calendar_events(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(CalendarEvent).filter(CalendarEvent.user_id == user.id).order_by(CalendarEvent.event_date.asc()).all()
    return [
        {
            "id": e.id,
            "title": e.title,
            "event_date": e.event_date,
            "deadline_type": e.deadline_type,
            "category": e.category,
            "description": e.description,
            "is_acknowledged": e.is_acknowledged,
        }
        for e in rows
    ]


@router.post("/api/calendar", status_code=status.HTTP_201_CREATED)
def create_calendar_event(payload: CalendarEventCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ev = CalendarEvent(user_id=user.id, **payload.model_dump())
    db.add(ev)
    db.commit()
    db.refresh(ev)
    return {"id": ev.id, "title": ev.title, "event_date": ev.event_date}


@router.delete("/api/calendar/{event_id}")
def delete_calendar_event(event_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ev = db.query(CalendarEvent).filter(CalendarEvent.id == event_id, CalendarEvent.user_id == user.id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Event not found")
    db.delete(ev)
    db.commit()
    return {"status": "deleted"}


@router.get("/api/calendar/{event_id}/ics")
def download_event_ics(event_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ev = db.query(CalendarEvent).filter(CalendarEvent.id == event_id, CalendarEvent.user_id == user.id).first()
    if not ev:
        raise HTTPException(status_code=404, detail="Event not found")
    dt = ev.event_date.replace("-", "")[:8]
    ics = (
        "BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//JanSeva AI//Citizen Reminder//EN\r\n"
        "BEGIN:VEVENT\r\n"
        f"UID:janseva-event-{ev.id}@janseva.local\r\n"
        f"DTSTART;VALUE=DATE:{dt}\r\n"
        f"SUMMARY:{ev.title}\r\n"
        f"DESCRIPTION:{ev.deadline_type} - {ev.description or ''}\r\n"
        "END:VEVENT\r\nEND:VCALENDAR\r\n"
    )
    return Response(content=ics, media_type="text/calendar", headers={"Content-Disposition": f"attachment; filename=event_{ev.id}.ics"})


# --- 6. JANSEVA LIVE RESEARCH STUDIO ---

@router.get("/api/research")
def list_research_sessions(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(ResearchSession).filter(ResearchSession.user_id == user.id).order_by(ResearchSession.created_at.desc()).all()
    return [
        {
            "id": r.id,
            "title": r.title,
            "query": r.query,
            "mode": r.mode,
            "summary": r.summary,
            "conflict_notes": r.conflict_notes,
            "created_at": r.created_at.isoformat(),
            "findings": [{"id": f.id, "heading": f.heading, "content": f.content, "source_url": f.source_url, "is_live": f.is_live} for f in r.findings],
            "sources": [{"id": s.id, "title": s.title, "url": s.url, "reliability_status": s.reliability_status, "is_live_fetched": s.is_live_fetched, "excerpt": s.excerpt} for s in r.sources],
        }
        for r in rows
    ]


@router.post("/api/research/search", status_code=status.HTTP_201_CREATED)
def run_research_session(
    request: Request,
    payload: LiveResearchRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    enforce_rate_limit(request, "live_research", settings.RATE_LIMIT_TOOLS_PER_MIN)
    # 1. Curated DB search
    terms = [t.lower() for t in payload.query.split() if len(t) > 1]
    all_schemes = db.query(GovernmentScheme).filter(GovernmentScheme.is_active.is_(True)).all()
    curated_hits = []
    for s in all_schemes:
        hay = f"{s.official_name} {s.short_name} {s.short_description} {s.benefit_summary}".lower()
        if any(t in hay for t in terms):
            curated_hits.append(s)

    live_res = None
    if payload.official_url:
        live_res = fetch_official_url_safely(payload.official_url)

    mode = "hybrid" if (live_res and live_res.get("ok")) else "curated"
    sess = ResearchSession(
        user_id=user.id,
        title=payload.title or f"Research: {payload.query[:60]}",
        query=payload.query,
        mode=mode,
        summary=(
            f"Found {len(curated_hits)} curated scheme record(s)."
            + (f" Live URL check ({live_res.get('url')}): {'live' if live_res.get('is_live') else 'cached/blocked'}." if live_res else "")
        ),
    )
    db.add(sess)
    db.flush()

    for s in curated_hits[:5]:
        db.add(
            ResearchFinding(
                session_id=sess.id,
                heading=s.official_name,
                content=f"[{s.verification_status}] {s.benefit_summary}",
                source_url=s.official_application_url,
                is_live=False,
            )
        )
        db.add(
            ResearchSource(
                session_id=sess.id,
                title=s.short_name,
                url=s.official_application_url or s.official_info_url or "https://www.myscheme.gov.in",
                authority=s.responsible_authority,
                reliability_status=s.verification_status,
                is_live_fetched=False,
                excerpt=s.short_description,
            )
        )

    if live_res:
        if live_res.get("ok"):
            db.add(
                ResearchFinding(
                    session_id=sess.id,
                    heading=f"Official Portal Fetch: {live_res.get('title')}",
                    content=live_res.get("excerpt", ""),
                    source_url=live_res.get("url"),
                    is_live=bool(live_res.get("is_live")),
                )
            )
            db.add(
                ResearchSource(
                    session_id=sess.id,
                    title=live_res.get("title", "Official Portal"),
                    url=live_res.get("url"),
                    reliability_status="LIVE_FETCHED" if live_res.get("is_live") else "CACHED",
                    is_live_fetched=bool(live_res.get("is_live")),
                    excerpt=live_res.get("excerpt", "")[:400],
                )
            )
        else:
            sess.conflict_notes = f"Live URL check note: {live_res.get('error')}"

    db.commit()
    return {"id": sess.id, "mode": sess.mode, "summary": sess.summary, "live_result": live_res}


# --- 7. AI FORM ASSISTANT & GRIEVANCE DRAFTER ---

@router.get("/api/forms")
def list_form_drafts(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(FormDraft).filter(FormDraft.user_id == user.id).order_by(FormDraft.updated_at.desc()).all()
    return [
        {
            "id": f.id,
            "title": f.title,
            "scheme_id": f.scheme_id,
            "fields_json": f.fields_json,
            "missing_fields": f.missing_fields,
            "warnings": f.warnings,
            "user_reviewed": f.user_reviewed,
        }
        for f in rows
    ]


@router.post("/api/forms/drafts", status_code=status.HTTP_201_CREATED)
def create_form_draft(payload: FormDraftCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    scheme = db.query(GovernmentScheme).filter(GovernmentScheme.id == payload.scheme_id).first() if payload.scheme_id else None
    doc_text = None
    if payload.document_id:
        doc = db.query(UploadedDocument).filter(UploadedDocument.id == payload.document_id, UploadedDocument.user_id == user.id).first()
        if doc and doc.extraction:
            doc_text = doc.extraction.extracted_text_redacted

    built = build_form_assistant_draft(scheme, user, doc_text)
    draft = FormDraft(
        user_id=user.id,
        scheme_id=payload.scheme_id,
        document_id=payload.document_id,
        title=payload.title or (f"{scheme.short_name} Form Preparation Draft" if scheme else "Citizen Form Draft"),
        fields_json=built["fields"],
        missing_fields=built["missing_fields"],
        warnings=built["warnings"],
        user_reviewed=False,
    )
    db.add(draft)
    db.commit()
    db.refresh(draft)
    return {"id": draft.id, "title": draft.title, **built}


@router.patch("/api/forms/drafts/{draft_id}")
def confirm_form_draft(draft_id: int, payload: FormDraftConfirm, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    draft = db.query(FormDraft).filter(FormDraft.id == draft_id, FormDraft.user_id == user.id).first()
    if not draft:
        raise HTTPException(status_code=404, detail="Form draft not found")
    draft.fields_json = payload.fields_json
    draft.user_reviewed = payload.user_reviewed
    db.commit()
    return {"id": draft.id, "user_reviewed": draft.user_reviewed}


@router.post("/api/grievance/draft")
def draft_grievance(payload: GrievanceRequest, user: User = Depends(get_current_user)):
    return generate_grievance_letter_draft(
        draft_type=payload.draft_type,
        language=payload.language,
        applicant_name=user.full_name,
        authority_name=payload.authority_name,
        scheme_name=payload.scheme_name,
        reference_number=payload.reference_number,
        facts=payload.facts,
        use_ai=payload.use_ai,
    )


# --- 8. BUSINESS STUDIO (CALCULATORS, PROJECTS, 20-SECTION REPORT) ---

@router.post("/api/business/calculators/advanced-emi")
def api_advanced_emi(payload: AdvancedEmiRequest):
    return calculate_advanced_emi(**payload.model_dump())


@router.post("/api/business/calculators/working-capital")
def api_working_capital(payload: WorkingCapitalRequest):
    return calculate_working_capital(**payload.model_dump())


@router.post("/api/business/calculators/break-even")
def api_break_even(payload: BreakEvenRequest):
    return calculate_break_even(**payload.model_dump())


@router.post("/api/business/calculators/cash-flow")
def api_cash_flow(payload: CashFlowRequest):
    return calculate_cash_flow(**payload.model_dump())


@router.post("/api/business/calculators/cash-flow/csv")
def api_cash_flow_csv(payload: CashFlowRequest):
    res = calculate_cash_flow(**payload.model_dump())
    csv_text = cash_flow_to_csv(res["projection"])
    return Response(content=csv_text, media_type="text/csv", headers={"Content-Disposition": "attachment; filename=janseva_cashflow.csv"})


@router.post("/api/business/calculators/subsidy")
def api_subsidy_estimate(payload: SubsidyEstimateRequest, db: Session = Depends(get_db)):
    return estimate_verified_subsidy(db, **payload.model_dump())


@router.get("/api/business/projects")
def list_business_projects(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(BusinessProject).filter(BusinessProject.user_id == user.id).order_by(BusinessProject.updated_at.desc()).all()
    return [
        {
            "id": p.id,
            "business_name": p.business_name,
            "category": p.category,
            "proposed_location": p.proposed_location,
            "own_contribution_inr": p.own_contribution_inr,
            "readiness": evaluate_business_readiness(p.readiness_completed_keys or []),
            "cost_summary": calculate_project_cost(
                [{"category": e.category, "item_name": e.item_name, "amount_inr": e.amount_inr, "is_working_capital": e.is_working_capital} for e in p.expenses],
                own_contribution_inr=p.own_contribution_inr,
            ),
        }
        for p in rows
    ]


@router.post("/api/business/projects", status_code=status.HTTP_201_CREATED)
def create_business_project(payload: BusinessProjectCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    proj = BusinessProject(
        user_id=user.id,
        business_name=payload.business_name,
        category=payload.category,
        proposed_location=payload.proposed_location,
        description=payload.description,
        products_services=payload.products_services,
        is_existing_business=payload.is_existing_business,
        own_contribution_inr=payload.own_contribution_inr,
        monthly_revenue_assumption_inr=payload.monthly_revenue_assumption_inr,
        monthly_operating_expense_inr=payload.monthly_operating_expense_inr,
        recommended_scheme_slug=payload.recommended_scheme_slug,
        readiness_completed_keys=payload.readiness_completed_keys,
    )
    db.add(proj)
    db.flush()
    for exp in payload.expenses:
        db.add(
            BusinessExpense(
                project_id=proj.id,
                category=str(exp.get("category", "equipment"))[:60],
                item_name=str(exp.get("item_name", "Item"))[:200],
                amount_inr=float(exp.get("amount_inr", 0)),
                is_working_capital=bool(exp.get("is_working_capital", False)),
            )
        )
    db.commit()
    db.refresh(proj)
    return {"id": proj.id, "business_name": proj.business_name}


@router.post("/api/business/projects/{project_id}/report", status_code=status.HTTP_201_CREATED)
def generate_business_project_report(
    project_id: int,
    use_ai_narrative: bool = False,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    proj = db.query(BusinessProject).filter(BusinessProject.id == project_id, BusinessProject.user_id == user.id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Business project not found")
    built = build_20_section_project_report(db, proj, user.full_name, use_ai_narrative=use_ai_narrative)
    rep = ProjectReportDraft(
        user_id=user.id,
        project_id=proj.id,
        title=f"20-Section Project Report — {proj.business_name}",
        sections_json=built["sections"],
        financial_summary=built["financial_summary"],
        pdf_path=built["pdf_path"],
    )
    db.add(rep)
    db.commit()
    db.refresh(rep)
    return {"report_id": rep.id, "title": rep.title, "sections": built["sections"], "financial_summary": built["financial_summary"]}


@router.get("/api/business/reports/{report_id}/download")
def download_business_report_pdf(report_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rep = db.query(ProjectReportDraft).filter(ProjectReportDraft.id == report_id, ProjectReportDraft.user_id == user.id).first()
    if not rep or not rep.pdf_path or not Path(rep.pdf_path).exists():
        raise HTTPException(status_code=404, detail="Business report PDF not found")
    return FileResponse(path=rep.pdf_path, media_type="application/pdf", filename=Path(rep.pdf_path).name)


# --- 9. DOCUMENT VALIDATOR, OCR STATUS, PDF TOOLS & BUNDLES ---

@router.get("/api/document-tools/capabilities")
def document_tools_capabilities():
    return {
        "ocr": get_ocr_capabilities(),
        "vault_encryption_enabled": settings.ENABLE_DOCUMENT_VAULT,
        "tools": ["merge", "split_reorder", "inspect", "image_to_pdf", "validate", "bundle_zip"],
    }


@router.post("/api/documents/{doc_id}/validate")
def validate_and_classify_doc(doc_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    doc = db.query(UploadedDocument).filter(UploadedDocument.id == doc_id, UploadedDocument.user_id == user.id).first()
    if not doc or not doc.extraction:
        raise HTTPException(status_code=404, detail="Document not found")
    res = classify_and_validate_document(doc.extraction.extracted_text_redacted, user_full_name=user.full_name)
    val = DocumentValidationResult(
        document_id=doc.id,
        user_id=user.id,
        predicted_category=res["predicted_category"],
        visible_indicators=res["visible_indicators"],
        validation_status=res["validation_status"],
        findings=res["findings"],
    )
    db.add(val)
    db.commit()
    return res


@router.post("/api/document-tools/inspect")
def api_inspect_pdf(file: UploadFile = File(...), user: User = Depends(get_current_user)):
    raw = file.file.read()
    return inspect_pdf_bytes(raw)


@router.post("/api/document-tools/merge")
def api_merge_pdfs(files: List[UploadFile] = File(...), user: User = Depends(get_current_user)):
    raw_list = [f.file.read() for f in files]
    merged = merge_pdf_bytes_list(raw_list)
    return Response(content=merged, media_type="application/pdf", headers={"Content-Disposition": "attachment; filename=janseva_merged.pdf"})


@router.post("/api/document-tools/split")
def api_split_pdf(
    file: UploadFile = File(...),
    pages: str = Form(default="1"),
    compress: bool = Form(default=False),
    user: User = Depends(get_current_user),
):
    page_nums = [int(x.strip()) for x in pages.split(",") if x.strip().isdigit()]
    raw = file.file.read()
    out_bytes = split_or_reorder_pdf(raw, page_nums, compress=compress)
    return Response(content=out_bytes, media_type="application/pdf", headers={"Content-Disposition": "attachment; filename=janseva_extracted.pdf"})


@router.post("/api/document-tools/image-to-pdf")
def api_image_to_pdf(files: List[UploadFile] = File(...), user: User = Depends(get_current_user)):
    raw_list = [f.file.read() for f in files]
    out_bytes = images_to_pdf_bytes(raw_list)
    return Response(content=out_bytes, media_type="application/pdf", headers={"Content-Disposition": "attachment; filename=janseva_images.pdf"})


@router.post("/api/document-tools/bundle", status_code=status.HTTP_201_CREATED)
def api_create_bundle(payload: BundleCreateRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    docs = (
        db.query(UploadedDocument)
        .filter(UploadedDocument.user_id == user.id, UploadedDocument.id.in_(payload.document_ids))
        .all()
    )
    if not docs:
        raise HTTPException(status_code=404, detail="No matching user-owned documents found")

    scheme_name = "General Citizen Application"
    if payload.scheme_id:
        sc = db.query(GovernmentScheme).filter(GovernmentScheme.id == payload.scheme_id).first()
        if sc:
            scheme_name = sc.official_name

    chk_items = []
    if payload.checklist_id:
        chk = db.query(DocumentChecklist).filter(DocumentChecklist.id == payload.checklist_id, DocumentChecklist.user_id == user.id).first()
        if chk:
            chk_items = [{"document_name": it.document_name, "status": it.status} for it in chk.items]

    selected_files = [
        {"original_filename": d.original_filename, "bytes": read_stored_document_bytes(Path(d.stored_filename))}
        for d in docs
    ]
    built = build_application_bundle_zip(user.id, payload.title, scheme_name, chk_items, selected_files)
    bundle = DocumentBundle(
        user_id=user.id,
        scheme_id=payload.scheme_id,
        title=payload.title,
        selected_document_ids=[d.id for d in docs],
        zip_path=built["zip_path"],
        manifest_json=built["manifest"],
    )
    db.add(bundle)
    db.commit()
    db.refresh(bundle)
    return {"id": bundle.id, "manifest": built["manifest"]}


@router.get("/api/document-tools/bundles/{bundle_id}/download")
def api_download_bundle(bundle_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    bundle = db.query(DocumentBundle).filter(DocumentBundle.id == bundle_id, DocumentBundle.user_id == user.id).first()
    if not bundle or not Path(bundle.zip_path).exists():
        raise HTTPException(status_code=404, detail="Bundle not found")
    return FileResponse(path=bundle.zip_path, media_type="application/zip", filename=Path(bundle.zip_path).name)


# --- 10. FEEDBACK & BACKGROUND JOBS ---

@router.post("/api/feedback", status_code=status.HTTP_201_CREATED)
def submit_feedback(payload: FeedbackCreate, user: Optional[User] = Depends(get_optional_user), db: Session = Depends(get_db)):
    fb = UserFeedback(
        user_id=user.id if user else None,
        category=payload.category,
        related_record=payload.related_record,
        description=payload.description,
        status="OPEN",
    )
    db.add(fb)
    db.commit()
    db.refresh(fb)
    return {"id": fb.id, "status": fb.status}


@router.get("/api/jobs")
def list_user_jobs(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(BackgroundJob).filter(BackgroundJob.user_id == user.id).order_by(BackgroundJob.created_at.desc()).limit(25).all()
    return [
        {
            "id": j.id,
            "job_uuid": j.job_uuid,
            "job_type": j.job_type,
            "status": j.status,
            "result_summary": j.result_summary,
            "created_at": j.created_at.isoformat(),
        }
        for j in rows
    ]
