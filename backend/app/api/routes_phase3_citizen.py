"""Phase 3 Citizen API Routes: Knowledge Graph, States/UTs Directory, Citizen Services, Life Events, Readiness & Conflicts."""
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models import CitizenService, PolicyArchiveRecord, User
from app.security.auth import get_current_user
from app.services.phase3_citizen import (
    LIFE_EVENT_CATALOG,
    compute_readiness_score,
    estimate_application_costs,
    get_life_event_recommendations,
    get_states_directory_overview,
)
from app.services.phase3_knowledge import (
    analyze_scheme_dependencies_and_conflicts,
    query_knowledge_graph,
)

router = APIRouter(tags=["phase3-citizen-knowledge"])


class SchemeConflictRequest(BaseModel):
    scheme_ids: List[int] = Field(min_length=1, max_length=10)


class CostEstimateRequest(BaseModel):
    scheme_slugs: List[str] = Field(min_length=1, max_length=10)


@router.get("/api/knowledge-graph")
def get_knowledge_graph(
    q: str = Query(default=""),
    entity_type: Optional[str] = Query(default=None),
    limit: int = Query(default=80, ge=5, le=200),
    db: Session = Depends(get_db),
):
    return query_knowledge_graph(db, q=q, entity_type=entity_type, limit=limit)


@router.post("/api/knowledge-graph/conflicts")
def check_scheme_conflicts(payload: SchemeConflictRequest, db: Session = Depends(get_db)):
    return analyze_scheme_dependencies_and_conflicts(db, payload.scheme_ids)


@router.get("/api/states-directory")
def list_states_and_uts(db: Session = Depends(get_db)):
    return get_states_directory_overview(db)


@router.get("/api/citizen-services")
def list_citizen_services(
    category: Optional[str] = Query(default=None),
    state: Optional[str] = Query(default=None),
    q: str = Query(default=""),
    db: Session = Depends(get_db),
):
    qry = db.query(CitizenService)
    if category:
        qry = qry.filter(CitizenService.category == category)
    if state:
        qry = qry.filter(CitizenService.state.ilike(f"%{state}%"))
    if q.strip():
        qry = qry.filter(CitizenService.name.ilike(f"%{q.strip()}%"))
    rows = qry.order_by(CitizenService.id.asc()).all()
    return [
        {
            "id": r.id,
            "slug": r.slug,
            "name": r.name,
            "category": r.category,
            "state": r.state,
            "official_portal": r.official_portal,
            "official_fee_display": r.official_fee_display,
            "processing_time_display": r.processing_time_display,
            "required_documents": r.required_documents,
            "steps": r.steps,
            "source_url": r.source_url,
            "verification_status": r.verification_status,
            "retrieved_at": r.retrieved_at.isoformat(),
        }
        for r in rows
    ]


@router.get("/api/life-events")
def list_life_events():
    return LIFE_EVENT_CATALOG


@router.get("/api/life-events/{event_key}")
def get_life_event_pack(event_key: str, db: Session = Depends(get_db)):
    return get_life_event_recommendations(db, event_key)


@router.get("/api/readiness-score")
def get_citizen_readiness_score(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return compute_readiness_score(db, user)


@router.post("/api/services/cost-estimate")
def estimate_service_and_scheme_costs(payload: CostEstimateRequest):
    return estimate_application_costs(payload.scheme_slugs)


@router.get("/api/policy-archive")
def list_policy_archive(db: Session = Depends(get_db)):
    rows = db.query(PolicyArchiveRecord).order_by(PolicyArchiveRecord.archived_at.desc()).all()
    return [
        {
            "id": r.id,
            "scheme_slug": r.scheme_slug,
            "official_name": r.official_name,
            "effective_date": r.effective_date,
            "source_url": r.source_url,
            "version_label": r.version_label,
            "summary": r.summary,
            "superseded_by": r.superseded_by,
            "verification_status": r.verification_status,
        }
        for r in rows
    ]
