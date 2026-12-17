from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models import (
    AgentRun,
    ApplicationRecord,
    AuditLog,
    EligibilityAssessment,
    GovernmentScheme,
    SchemeEligibilityRule,
    SchemeSource,
    SourceVerificationRecord,
    User,
)
from app.schemas.all import (
    AdminRuleCreate,
    AdminSchemeCreate,
    AdminSourceCreate,
    AdminSourceStatusUpdate,
)
from app.security.auth import log_audit_event, require_admin
from app.services.ollama_client import check_ollama_health

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/health")
def admin_health(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    schemes_total = db.query(GovernmentScheme).count()
    verified_count = db.query(GovernmentScheme).filter(GovernmentScheme.verification_status == "VERIFIED").count()
    unverified_count = db.query(GovernmentScheme).filter(GovernmentScheme.verification_status == "UNVERIFIED").count()
    sources_total = db.query(SchemeSource).count()
    stale_sources = db.query(SchemeSource).filter(SchemeSource.is_stale.is_(True)).count()
    runs_total = db.query(AgentRun).count()
    fallback_runs = db.query(AgentRun).filter(AgentRun.fallback_activated.is_(True)).count()

    return {
        "ollama": check_ollama_health(),
        "counts": {
            "schemes_total": schemes_total,
            "verified_schemes": verified_count,
            "unverified_schemes": unverified_count,
            "sources_total": sources_total,
            "stale_sources": stale_sources,
            "agent_runs_total": runs_total,
            "fallback_runs": fallback_runs,
            "registered_users": db.query(User).count(),
            "assessments_run": db.query(EligibilityAssessment).count(),
            "tracked_applications": db.query(ApplicationRecord).count(),
        },
    }


@router.get("/schemes")
def admin_list_schemes(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    schemes = db.query(GovernmentScheme).order_by(GovernmentScheme.id.asc()).all()
    return [
        {
            "id": s.id,
            "slug": s.slug,
            "official_name": s.official_name,
            "short_name": s.short_name,
            "jurisdiction": s.jurisdiction,
            "state_name": s.state_name,
            "verification_status": s.verification_status,
            "is_active": s.is_active,
            "sources_count": len(s.sources),
            "rules_count": len(s.eligibility_rules),
            "unverified_rules_count": sum(1 for r in s.eligibility_rules if not r.is_verified),
        }
        for s in schemes
    ]


@router.post("/schemes", status_code=status.HTTP_201_CREATED)
def admin_create_scheme(
    payload: AdminSchemeCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    if db.query(GovernmentScheme).filter(GovernmentScheme.slug == payload.slug).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Scheme slug already exists")
    scheme = GovernmentScheme(**payload.model_dump())
    if payload.verification_status == "VERIFIED":
        scheme.last_verified_at = datetime.now(timezone.utc)
    db.add(scheme)
    db.commit()
    db.refresh(scheme)
    log_audit_event(db, "admin_create_scheme", "government_scheme", user_id=admin.id, resource_id=str(scheme.id))
    return {"id": scheme.id, "slug": scheme.slug, "verification_status": scheme.verification_status}


@router.get("/sources")
def admin_list_sources(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    sources = db.query(SchemeSource).order_by(SchemeSource.id.asc()).all()
    return [
        {
            "id": src.id,
            "scheme_id": src.scheme_id,
            "scheme_name": src.scheme.short_name if src.scheme else "",
            "source_title": src.source_title,
            "source_url": src.source_url,
            "authority": src.authority,
            "verification_status": src.verification_status,
            "is_stale": src.is_stale,
            "review_notes": src.review_notes,
            "retrieved_at": src.retrieved_at.isoformat() if src.retrieved_at else None,
            "last_reviewed_at": src.last_reviewed_at.isoformat() if src.last_reviewed_at else None,
        }
        for src in sources
    ]


@router.post("/sources", status_code=status.HTTP_201_CREATED)
def admin_create_source(
    payload: AdminSourceCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    scheme = db.query(GovernmentScheme).filter(GovernmentScheme.id == payload.scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scheme not found")
    src = SchemeSource(**payload.model_dump(), last_reviewed_at=datetime.now(timezone.utc))
    db.add(src)
    db.commit()
    db.refresh(src)
    log_audit_event(db, "admin_create_source", "scheme_source", user_id=admin.id, resource_id=str(src.id))
    return {"id": src.id, "verification_status": src.verification_status}


@router.patch("/sources/{source_id}")
def admin_update_source_status(
    source_id: int,
    payload: AdminSourceStatusUpdate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    src = db.query(SchemeSource).filter(SchemeSource.id == source_id).first()
    if not src:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Source not found")

    prev = src.verification_status
    src.verification_status = payload.verification_status
    if payload.review_notes is not None:
        src.review_notes = payload.review_notes
    if payload.is_stale is not None:
        src.is_stale = payload.is_stale
    src.last_reviewed_at = datetime.now(timezone.utc)

    db.add(
        SourceVerificationRecord(
            source_id=src.id,
            reviewer_user_id=admin.id,
            previous_status=prev,
            new_status=payload.verification_status,
            notes=payload.review_notes,
        )
    )
    if src.scheme and payload.verification_status == "VERIFIED":
        src.scheme.verification_status = "VERIFIED"
        src.scheme.last_verified_at = datetime.now(timezone.utc)

    db.commit()
    log_audit_event(db, "admin_verify_source", "scheme_source", user_id=admin.id, resource_id=str(src.id))
    return {"id": src.id, "verification_status": src.verification_status, "is_stale": src.is_stale}


@router.post("/rules", status_code=status.HTTP_201_CREATED)
def admin_create_rule(
    payload: AdminRuleCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    scheme = db.query(GovernmentScheme).filter(GovernmentScheme.id == payload.scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scheme not found")
    rule = SchemeEligibilityRule(**payload.model_dump())
    db.add(rule)
    db.commit()
    db.refresh(rule)
    log_audit_event(db, "admin_create_rule", "scheme_eligibility_rule", user_id=admin.id, resource_id=str(rule.id))
    return {"id": rule.id, "rule_key": rule.rule_key}


@router.get("/agent-runs")
def admin_agent_runs(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    runs = db.query(AgentRun).order_by(AgentRun.created_at.desc()).limit(40).all()
    return [
        {
            "id": r.id,
            "run_uuid": r.run_uuid,
            "routed_workflow": r.routed_workflow,
            "model_identifier": r.model_identifier,
            "fallback_activated": r.fallback_activated,
            "status": r.status,
            "total_duration_ms": r.total_duration_ms,
            "model_duration_ms": r.model_duration_ms,
            "retrieved_source_ids": r.retrieved_source_ids,
            "prompt_tokens": r.prompt_tokens,
            "completion_tokens": r.completion_tokens,
            "error_details": r.error_details,
            "created_at": r.created_at.isoformat(),
            "tool_calls": [
                {
                    "tool_name": tc.tool_name,
                    "status": tc.status,
                    "duration_ms": tc.duration_ms,
                    "result_summary": tc.result_summary,
                }
                for tc in r.tool_calls
            ],
        }
        for r in runs
    ]


@router.get("/audit-logs")
def admin_audit_logs(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(50).all()
    return [
        {
            "id": l.id,
            "user_id": l.user_id,
            "action": l.action,
            "resource_type": l.resource_type,
            "resource_id": l.resource_id,
            "details": l.details,
            "created_at": l.created_at.isoformat(),
        }
        for l in logs
    ]
