"""Phase 3 Citizen Ecosystem: Life Events, Readiness Score, Cost Estimator, Process Simulator & Helplines."""
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session
from app.models import (
    ApplicationRecord,
    CitizenService,
    DocumentChecklist,
    EligibilityAssessment,
    GovernmentScheme,
    SavedScheme,
    UploadedDocument,
    User,
    UserProfile,
    UserReadinessAssessment,
)
from app.services.scheme_seed_data_p3 import (
    ALL_INDIA_STATES_UTS,
    CURATED_OPEN_DATA_BUDGET,
    VERIFIED_HELPLINES,
)

LIFE_EVENT_CATALOG = [
    {
        "key": "starting_business",
        "title": "Starting or Expanding a Small Business (MSME)",
        "description": "Discover registration, collateral-free credit, and capital subsidy pathways.",
        "recommended_scheme_slugs": ["udyam-registration", "pm-mudra-yojana", "pmegp-kvic", "maharashtra-cmegp", "cgtmse-credit-guarantee"],
        "recommended_service_slugs": ["central-udyam-msme-reg", "mh-domicile-certificate"],
    },
    {
        "key": "higher_education",
        "title": "College Admission & Scholarship Preparation",
        "description": "Scholarship portals, income/caste/domicile certificates, and skill apprenticeships.",
        "recommended_scheme_slugs": ["national-scholarship-portal", "mahadbt-maharashtra-scholarships", "naps-apprenticeship", "pmkvy-skill-india"],
        "recommended_service_slugs": ["mh-income-certificate", "mh-caste-certificate", "mh-domicile-certificate"],
    },
    {
        "key": "agriculture_season",
        "title": "Farmer Support & Crop Season Planning",
        "description": "Direct income support, crop insurance, and farm credit resources.",
        "recommended_scheme_slugs": ["pm-kisan", "namo-shetkari-maharashtra", "kisan-credit-card", "pm-fasal-bima-yojana", "agriculture-infrastructure-fund"],
        "recommended_service_slugs": ["mh-income-certificate"],
    },
    {
        "key": "family_health_security",
        "title": "Family Health, Insurance & Pension Security",
        "description": "Hospitalization cover, micro-insurance, rooftop solar subsidy, and old-age pension.",
        "recommended_scheme_slugs": ["ayushman-bharat-pmjay", "pm-suraksha-bima-yojana", "pm-jeevan-jyoti-bima-yojana", "atal-pension-yojana", "pm-surya-ghar-muft-bijli"],
        "recommended_service_slugs": ["mh-income-certificate"],
    },
    {
        "key": "women_welfare_livelihood",
        "title": "Women Financial Inclusion & Welfare",
        "description": "Savings, maternity benefits, SHG livelihoods, and state DBT support.",
        "recommended_scheme_slugs": ["majhi-ladki-bahin-maharashtra", "pm-matru-vandana-yojana", "sukanya-samriddhi-yojana", "day-nrlm-lakhpati-didi", "pm-jan-dhan-yojana"],
        "recommended_service_slugs": ["mh-income-certificate", "mh-domicile-certificate"],
    },
    {
        "key": "job_seeker_career",
        "title": "Job Search, Skilling & Apprenticeship",
        "description": "National Career Service registration, PMKVY training, and NAPS apprenticeships.",
        "recommended_scheme_slugs": ["national-career-service", "pmkvy-skill-india", "naps-apprenticeship"],
        "recommended_service_slugs": ["mh-domicile-certificate", "central-rti-online"],
    },
]


def get_life_event_recommendations(db: Session, event_key: str) -> Dict[str, Any]:
    event = next((e for e in LIFE_EVENT_CATALOG if e["key"] == event_key), None)
    if not event:
        event = LIFE_EVENT_CATALOG[0]

    schemes = db.query(GovernmentScheme).filter(GovernmentScheme.slug.in_(event["recommended_scheme_slugs"])).all()
    services = db.query(CitizenService).filter(CitizenService.slug.in_(event["recommended_service_slugs"])).all()

    return {
        "life_event": {"key": event["key"], "title": event["title"], "description": event["description"]},
        "schemes": [
            {
                "id": s.id,
                "slug": s.slug,
                "short_name": s.short_name,
                "benefit_summary": s.benefit_summary,
                "verification_status": s.verification_status,
                "official_application_url": s.official_application_url,
            }
            for s in schemes
        ],
        "services": [
            {
                "id": sv.id,
                "slug": sv.slug,
                "name": sv.name,
                "category": sv.category,
                "official_portal": sv.official_portal,
                "official_fee_display": sv.official_fee_display,
            }
            for sv in services
        ],
    }


def compute_readiness_score(db: Session, user: User) -> Dict[str, Any]:
    """Deterministic Citizen Readiness Score based on actual user preparation artifacts."""
    prof = db.query(UserProfile).filter(UserProfile.user_id == user.id).first()
    profile_fields = [
        bool(prof and prof.age),
        bool(prof and prof.state),
        bool(prof and prof.occupation),
        bool(prof and prof.residence_type),
        bool(prof and prof.annual_income_inr is not None),
    ]
    profile_score = int((sum(profile_fields) / 5) * 25)

    assessments_cnt = db.query(EligibilityAssessment).filter(EligibilityAssessment.user_id == user.id).count()
    elig_score = 20 if assessments_cnt > 0 else 0

    checklists = db.query(DocumentChecklist).filter(DocumentChecklist.user_id == user.id).all()
    doc_score = 0
    if checklists:
        ratios = []
        for c in checklists:
            tot = len(c.items)
            done = sum(1 for i in c.items if i.status in ("AVAILABLE", "NOT_APPLICABLE"))
            ratios.append(done / tot if tot else 0.0)
        doc_score = int((sum(ratios) / len(ratios)) * 25)

    uploads_confirmed = (
        db.query(UploadedDocument)
        .filter(UploadedDocument.user_id == user.id)
        .count()
    )
    upload_score = min(15, uploads_confirmed * 5)

    saved_cnt = db.query(SavedScheme).filter(SavedScheme.user_id == user.id).count()
    apps_cnt = db.query(ApplicationRecord).filter(ApplicationRecord.user_id == user.id).count()
    engagement_score = min(15, (saved_cnt * 3) + (apps_cnt * 6))

    total = profile_score + elig_score + doc_score + upload_score + engagement_score
    actions: List[str] = []
    if profile_score < 25:
        actions.append("Complete your age, state, occupation, and annual income range in Profile Settings.")
    if elig_score == 0:
        actions.append("Run the deterministic Eligibility Wizard to map matching schemes.")
    if doc_score < 15:
        actions.append("Generate and mark available documents in your Scheme Document Checklist.")
    if upload_score == 0:
        actions.append("Upload and inspect a synthetic sample document in Document Center to test OCR & validation.")
    if apps_cnt == 0:
        actions.append("Save a target scheme and start a manual Application Preparation record.")

    dims = {
        "profile_completeness_25": profile_score,
        "eligibility_screened_20": elig_score,
        "checklist_readiness_25": doc_score,
        "document_vault_verified_15": upload_score,
        "journey_engagement_15": engagement_score,
    }
    rec = UserReadinessAssessment(
        user_id=user.id,
        total_score=total,
        dimension_scores=dims,
        action_items=actions,
    )
    db.add(rec)
    db.commit()
    return {
        "total_score": total,
        "max_score": 100,
        "dimensions": dims,
        "action_items": actions,
        "disclaimer": "Readiness Score measures your local preparation completeness, NOT government approval probability.",
    }


def estimate_application_costs(scheme_slugs: List[str]) -> Dict[str, Any]:
    """Deterministic fee lookup from verified portal policies; zero invented fees."""
    known_fees = {
        "udyam-registration": {"fee_inr": 0, "notes": "Official Udyam Registration is completely free on udyamregistration.gov.in."},
        "national-career-service": {"fee_inr": 0, "notes": "NCS registration and job matching are completely free on ncs.gov.in."},
        "pm-mudra-yojana": {"fee_inr": 0, "notes": "No portal fee for JanSamarth; bank processing charges depend on lender/MSME rules."},
        "pm-svanidhi": {"fee_inr": 0, "notes": "Collateral-free; banks do not charge processing fees under PM SVANidhi guidelines."},
        "rti-online": {"fee_inr": 10, "notes": "₹10 statutory fee on rtionline.gov.in (₹0 for BPL applicants with valid BPL proof)."},
    }
    items = []
    for slug in scheme_slugs:
        info = known_fees.get(
            slug,
            {"fee_inr": None, "notes": "Official application fee/stamp charges vary or are ₹0; confirm directly on the .gov.in portal."},
        )
        items.append({"slug": slug, **info})
    return {
        "items": items,
        "warning": "JanSeva AI never charges or processes government application fees. Beware of third-party advance-fee fraud.",
    }


def get_states_directory_overview(db: Session) -> Dict[str, Any]:
    schemes = db.query(GovernmentScheme).all()
    central_count = sum(1 for s in schemes if s.jurisdiction == "central")
    state_counts: Dict[str, int] = {}
    for s in schemes:
        if s.state_name:
            state_counts[s.state_name] = state_counts.get(s.state_name, 0) + 1

    enriched = []
    for st in ALL_INDIA_STATES_UTS:
        enriched.append({
            **st,
            "state_specific_catalog_count": state_counts.get(st["name"], 0),
            "central_applicable_count": central_count,
        })
    return {
        "total_states": sum(1 for s in ALL_INDIA_STATES_UTS if s["type"] == "State"),
        "total_union_territories": sum(1 for s in ALL_INDIA_STATES_UTS if s["type"] == "Union Territory"),
        "central_catalog_count": central_count,
        "jurisdictions": enriched,
        "helplines": VERIFIED_HELPLINES,
        "open_data_budget": CURATED_OPEN_DATA_BUDGET,
    }
