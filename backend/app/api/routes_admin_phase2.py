"""Phase 2 Admin endpoints: Evaluations, Source Versioning, Feedback, Feature Flags, Monitoring, Backup."""
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.db.session import get_db
from app.models import (
    BackgroundJob,
    EvaluationRun,
    PromptVersion,
    SchemeSource,
    SourceReviewTask,
    SourceVersion,
    User,
    UserFeedback,
)
from app.security.auth import log_audit_event, require_admin
from app.services.live_research import check_and_version_source
from app.services.phase2_services import create_project_backup, run_evaluation_suite

router = APIRouter(prefix="/api/admin", tags=["admin-phase2"])
settings = get_settings()


class FeedbackUpdate(BaseModel):
    status: str
    admin_notes: str | None = None


@router.get("/evaluations")
def list_evaluations(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    runs = db.query(EvaluationRun).order_by(EvaluationRun.created_at.desc()).limit(20).all()
    return [
        {
            "id": r.id,
            "run_uuid": r.run_uuid,
            "mode": r.mode,
            "total_cases": r.total_cases,
            "passed_cases": r.passed_cases,
            "duration_ms": r.duration_ms,
            "results_json": r.results_json,
            "created_at": r.created_at.isoformat(),
        }
        for r in runs
    ]


@router.post("/evaluations/run")
def trigger_evaluation(mode: str = "deterministic", admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    res = run_evaluation_suite(db, mode=mode)
    log_audit_event(db, "admin_run_evaluation", "evaluation_run", user_id=admin.id, resource_id=res["run_uuid"])
    return res


@router.get("/prompts")
def list_prompts(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    rows = db.query(PromptVersion).all()
    return [
        {
            "id": p.id,
            "prompt_key": p.prompt_key,
            "version": p.version,
            "purpose": p.purpose,
            "model_target": p.model_target,
            "is_active": p.is_active,
        }
        for p in rows
    ]


@router.get("/source-versions")
def list_source_versions(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    versions = db.query(SourceVersion).order_by(SourceVersion.captured_at.desc()).limit(30).all()
    reviews = db.query(SourceReviewTask).order_by(SourceReviewTask.created_at.desc()).limit(30).all()
    return {
        "versions": [
            {
                "id": v.id,
                "source_id": v.source_id,
                "version_number": v.version_number,
                "content_checksum": v.content_checksum,
                "diff_summary": v.diff_summary,
                "captured_at": v.captured_at.isoformat(),
            }
            for v in versions
        ],
        "review_tasks": [
            {
                "id": t.id,
                "source_id": t.source_id,
                "reason": t.reason,
                "status": t.status,
                "created_at": t.created_at.isoformat(),
            }
            for t in reviews
        ],
    }


@router.post("/sources/{source_id}/refresh")
def admin_refresh_source(source_id: int, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    src = db.query(SchemeSource).filter(SchemeSource.id == source_id).first()
    if not src:
        raise HTTPException(status_code=404, detail="Source not found")
    res = check_and_version_source(db, src)
    log_audit_event(db, "admin_refresh_source", "scheme_source", user_id=admin.id, resource_id=str(source_id))
    return res


@router.get("/feedback")
def admin_list_feedback(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    rows = db.query(UserFeedback).order_by(UserFeedback.created_at.desc()).limit(50).all()
    return [
        {
            "id": f.id,
            "category": f.category,
            "related_record": f.related_record,
            "description": f.description,
            "status": f.status,
            "admin_notes": f.admin_notes,
            "created_at": f.created_at.isoformat(),
        }
        for f in rows
    ]


@router.patch("/feedback/{fb_id}")
def admin_update_feedback(fb_id: int, payload: FeedbackUpdate, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    fb = db.query(UserFeedback).filter(UserFeedback.id == fb_id).first()
    if not fb:
        raise HTTPException(status_code=404, detail="Feedback not found")
    fb.status = payload.status
    if payload.admin_notes is not None:
        fb.admin_notes = payload.admin_notes
    db.commit()
    return {"id": fb.id, "status": fb.status}


@router.get("/feature-flags")
def admin_feature_flags(admin: User = Depends(require_admin)):
    return {
        "ENABLE_LIVE_RESEARCH": settings.ENABLE_LIVE_RESEARCH,
        "ENABLE_OCR": settings.ENABLE_OCR,
        "ENABLE_VOICE": settings.ENABLE_VOICE,
        "ENABLE_DOCUMENT_VAULT": settings.ENABLE_DOCUMENT_VAULT,
        "ENABLE_SOURCE_REFRESH": settings.ENABLE_SOURCE_REFRESH,
        "ENABLE_LOCAL_LLM": settings.ENABLE_LOCAL_LLM,
        "ENABLE_PUBLIC_DEMO": settings.ENABLE_PUBLIC_DEMO,
        "ENABLE_ADMIN": settings.ENABLE_ADMIN,
        "ENABLE_BACKGROUND_JOBS": settings.ENABLE_BACKGROUND_JOBS,
    }


@router.post("/backup")
def admin_create_backup(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    res = create_project_backup(settings.DATABASE_URL)
    log_audit_event(db, "admin_backup", "database", user_id=admin.id, details=res)
    return res


@router.get("/jobs")
def admin_list_jobs(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    rows = db.query(BackgroundJob).order_by(BackgroundJob.created_at.desc()).limit(30).all()
    return [{"id": j.id, "job_uuid": j.job_uuid, "job_type": j.job_type, "status": j.status} for j in rows]
