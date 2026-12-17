"""Phase 3 AI Studio API Routes: Deep Research, Fact Checker, Compare, Doc Chat, App Review, Workflows, Approvals, Replay & 50-Case Eval."""
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.db.session import get_db
from app.models import (
    AIWorkflow,
    AgentRun,
    ApprovalRequest,
    FactCheckLog,
    User,
)
from app.security.auth import get_current_user, log_audit_event, require_admin
from app.security.rate_limit import enforce_rate_limit
from app.services.model_router import model_router
from app.services.phase3_ai import (
    chat_over_user_document,
    compare_local_models,
    execute_visual_workflow,
    fact_check_claim,
    review_application_readiness,
    run_deep_research,
    run_expanded_eval_suite,
)
from app.services.semantic_cache import semantic_cache

router = APIRouter(tags=["phase3-ai-studio"])
settings = get_settings()


class DeepResearchRequest(BaseModel):
    topic: str = Field(min_length=3, max_length=300)
    language: str = "en"


class FactCheckRequest(BaseModel):
    claim: str = Field(min_length=4, max_length=500)


class ModelCompareRequest(BaseModel):
    query: str = Field(min_length=4, max_length=300)
    models: Optional[List[str]] = None


class DocChatRequest(BaseModel):
    document_id: int
    question: str = Field(min_length=2, max_length=400)


class AppReviewRequest(BaseModel):
    scheme_slug: str


class WorkflowCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    description: Optional[str] = None
    nodes_json: List[Dict[str, Any]] = Field(default_factory=lambda: [{"id": "n1", "type": "search_schemes"}, {"id": "n2", "type": "check_eligibility"}])
    edges_json: List[Dict[str, Any]] = Field(default_factory=lambda: [{"from": "n1", "to": "n2"}])


class WorkflowRunRequest(BaseModel):
    query: str = Field(min_length=2, max_length=300)


class ApprovalCreateRequest(BaseModel):
    action_type: str = Field(min_length=2, max_length=80)
    target_summary: str = Field(min_length=3, max_length=255)
    payload_json: Dict[str, Any] = Field(default_factory=dict)


class ApprovalDecisionRequest(BaseModel):
    status: str = Field(pattern="^(APPROVED|REJECTED)$")
    decision_notes: Optional[str] = None


@router.get("/api/ai/router-metrics")
def get_router_and_cache_metrics(user: User = Depends(get_current_user)):
    return {"router": model_router.get_metrics(), "semantic_cache": semantic_cache.stats()}


@router.post("/api/ai/deep-research")
def trigger_deep_research(payload: DeepResearchRequest, request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    enforce_rate_limit(request, "ai_deep_research", settings.RATE_LIMIT_AI_PER_MIN, account_key=user.id)
    return run_deep_research(db, user, payload.topic, payload.language)


@router.post("/api/ai/fact-check")
def run_fact_check(payload: FactCheckRequest, request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    enforce_rate_limit(request, "ai_fact_check", settings.RATE_LIMIT_AI_PER_MIN, account_key=user.id)
    return fact_check_claim(db, user, payload.claim)


@router.get("/api/ai/fact-check/history")
def list_fact_check_history(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(FactCheckLog).filter(FactCheckLog.user_id == user.id).order_by(FactCheckLog.created_at.desc()).limit(25).all()
    return [
        {"id": r.id, "claim_text": r.claim_text, "verdict": r.verdict, "explanation": r.explanation, "citations": r.citations, "created_at": r.created_at.isoformat()}
        for r in rows
    ]


@router.post("/api/ai/compare-models")
def compare_models(payload: ModelCompareRequest, request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    enforce_rate_limit(request, "ai_compare", 10, account_key=user.id)
    return compare_local_models(db, payload.query, payload.models)


@router.post("/api/ai/document-chat")
def doc_chat(payload: DocChatRequest, request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    enforce_rate_limit(request, "ai_doc_chat", settings.RATE_LIMIT_AI_PER_MIN, account_key=user.id)
    return chat_over_user_document(db, user, payload.document_id, payload.question)


@router.post("/api/ai/review-application")
def ai_application_reviewer(payload: AppReviewRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    res = review_application_readiness(db, user, payload.scheme_slug)
    if not res.get("ok"):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=res.get("error", "Scheme not found"))
    return res


@router.get("/api/ai/workflows")
def list_workflows(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(AIWorkflow).filter(AIWorkflow.user_id == user.id).order_by(AIWorkflow.updated_at.desc()).all()
    return [
        {
            "id": w.id,
            "name": w.name,
            "description": w.description,
            "nodes_json": w.nodes_json,
            "edges_json": w.edges_json,
            "last_run_result": w.last_run_result,
            "updated_at": w.updated_at.isoformat(),
        }
        for w in rows
    ]


@router.post("/api/ai/workflows", status_code=status.HTTP_201_CREATED)
def create_workflow(payload: WorkflowCreateRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    wf = AIWorkflow(
        user_id=user.id,
        name=payload.name.strip(),
        description=payload.description,
        nodes_json=payload.nodes_json,
        edges_json=payload.edges_json,
    )
    db.add(wf)
    db.commit()
    db.refresh(wf)
    return {"id": wf.id, "name": wf.name}


@router.post("/api/ai/workflows/{wf_id}/run")
def run_workflow(wf_id: int, payload: WorkflowRunRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    wf = db.query(AIWorkflow).filter(AIWorkflow.id == wf_id, AIWorkflow.user_id == user.id).first()
    if not wf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found")
    return execute_visual_workflow(db, user, wf, payload.query)


@router.get("/api/ai/approvals")
def list_approvals(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(ApprovalRequest).filter(ApprovalRequest.user_id == user.id).order_by(ApprovalRequest.created_at.desc()).all()
    return [
        {
            "id": r.id,
            "action_type": r.action_type,
            "target_summary": r.target_summary,
            "payload_json": r.payload_json,
            "status": r.status,
            "decision_notes": r.decision_notes,
            "created_at": r.created_at.isoformat(),
            "decided_at": r.decided_at.isoformat() if r.decided_at else None,
        }
        for r in rows
    ]


@router.post("/api/ai/approvals", status_code=status.HTTP_201_CREATED)
def create_approval_request(payload: ApprovalCreateRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    req = ApprovalRequest(
        user_id=user.id,
        action_type=payload.action_type,
        target_summary=payload.target_summary,
        payload_json=payload.payload_json,
        status="PENDING",
    )
    db.add(req)
    db.commit()
    db.refresh(req)
    return {"id": req.id, "status": req.status}


@router.post("/api/ai/approvals/{req_id}/decide")
def decide_approval(req_id: int, payload: ApprovalDecisionRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    req = db.query(ApprovalRequest).filter(ApprovalRequest.id == req_id, ApprovalRequest.user_id == user.id).first()
    if not req:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Approval request not found")
    if not db.query(ApprovalRequest).filter_by(id=req.id, user_id=user.id, status="PENDING").update({"status": payload.status}):
        raise HTTPException(status_code=409, detail="Decision already recorded")
    req.decision_notes = payload.decision_notes
    req.decided_at = datetime.now(timezone.utc)
    db.commit()
    log_audit_event(db, f"hitl_{payload.status.lower()}", "approval_request", user_id=user.id, resource_id=str(req.id))
    return {"id": req.id, "status": req.status}


@router.get("/api/admin/agent-replay")
def agent_execution_replay(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    runs = db.query(AgentRun).order_by(AgentRun.created_at.desc()).limit(35).all()
    return [
        {
            "run_uuid": r.run_uuid,
            "user_id": r.user_id,
            "workflow": r.routed_workflow,
            "model": r.model_identifier,
            "fallback": r.fallback_activated,
            "status": r.status,
            "total_ms": r.total_duration_ms,
            "model_ms": r.model_duration_ms,
            "prompt_tokens": r.prompt_tokens,
            "completion_tokens": r.completion_tokens,
            "error_details": r.error_details,
            "tools": [{"tool_name": tc.tool_name, "status": tc.status, "ms": tc.duration_ms, "result_summary": tc.result_summary} for tc in r.tool_calls],
            "created_at": r.created_at.isoformat(),
        }
        for r in runs
    ]


@router.post("/api/admin/evaluations/run-v3")
def trigger_v3_50_case_evaluation(mode: str = "deterministic", admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    res = run_expanded_eval_suite(db, mode=mode)
    log_audit_event(db, "admin_run_evaluation_v3", "evaluation_run", user_id=admin.id, resource_id=res["run_uuid"])
    return res
