"""Explicit /api/v1 versioned compatibility endpoints."""
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.api.routes_auth import health_check
from app.api.routes_phase3_citizen import get_knowledge_graph, list_citizen_services, list_states_and_uts
from app.api.routes_schemes import search_schemes
from app.db.session import get_db

router = APIRouter(prefix="/api/v1", tags=["api-v1-compat"])


@router.get("/health")
def v1_health(db: Session = Depends(get_db)):
    return health_check(db=db)


@router.get("/schemes")
def v1_schemes(
    limit: int = Query(default=24, ge=1, le=200),
    page: int = Query(default=1, ge=1),
    q: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    jurisdiction: Optional[str] = Query(default=None),
    verification_status: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    return search_schemes(
        q=q,
        category=category,
        jurisdiction=jurisdiction,
        state=None,
        beneficiary=None,
        verification_status=verification_status,
        loan_only=None,
        sort="relevance",
        page=page,
        page_size=limit,
        user=None,
        db=db,
    )


@router.get("/citizen-services")
def v1_citizen_services(db: Session = Depends(get_db)):
    return list_citizen_services(category=None, state=None, q="", db=db)


@router.get("/states-directory")
def v1_states_directory(db: Session = Depends(get_db)):
    return list_states_and_uts(db=db)


@router.get("/knowledge-graph")
def v1_knowledge_graph(q: str = "", db: Session = Depends(get_db)):
    return get_knowledge_graph(q=q, entity_type=None, limit=80, db=db)
