"""v6.0.0-rc2 routes: AI memory, visual workflows/replay, document versions, OCR mapping, alerts, business insights."""
from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models import (
    AIMemory,
    AIWorkflow,
    DocumentExtraction,
    DocumentVersion,
    UploadedDocument,
    User,
    WorkflowRun,
    WorkspaceDocument,
)
from app.security.auth import get_current_user, log_audit_event, require_admin
from app.services import v6_ai_services as svc
from app.services.v5_services import run_eval_250_suite
from app.services.v6_eval import run_eval_250_rc2_suite

router = APIRouter(prefix="/api/v6", tags=["v6-rc2-ai"])


# ---------------------------------------------------------------------------
# Memory
# ---------------------------------------------------------------------------


class MemoryCreateRequest(BaseModel):
    key: str = Field(min_length=1, max_length=80)
    content: str = Field(min_length=1, max_length=1200)
    category: str = Field(default="preference", max_length=40)
    is_enabled: bool = True

    @field_validator("key")
    @classmethod
    def clean_key(cls, value: str) -> str:
        cleaned = value.strip().lower().replace(" ", "_")
        if not cleaned or any(c not in "abcdefghijklmnopqrstuvwxyz0123456789_-" for c in cleaned):
            raise ValueError("key may contain lowercase letters, digits, underscore or hyphen")
        return cleaned


class MemoryUpdateRequest(BaseModel):
    content: Optional[str] = Field(default=None, min_length=1, max_length=1200)
    category: Optional[str] = Field(default=None, max_length=40)
    is_enabled: Optional[bool] = None


@router.get("/memory")
def list_memories(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(AIMemory)
        .filter(AIMemory.user_id == user.id)
        .order_by(AIMemory.updated_at.desc(), AIMemory.id.desc())
        .all()
    )
    return {"memories": [svc.serialize_memory(r) for r in rows], "max_memories": svc.MAX_MEMORIES}


@router.post("/memory", status_code=status.HTTP_201_CREATED)
def create_memory(
    payload: MemoryCreateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    count = db.query(AIMemory).filter(AIMemory.user_id == user.id).count()
    if count >= svc.MAX_MEMORIES:
        raise HTTPException(status_code=409, detail=f"Maximum {svc.MAX_MEMORIES} memories allowed")
    if (
        db.query(AIMemory.id)
        .filter(AIMemory.user_id == user.id, AIMemory.memory_key == payload.key)
        .first()
    ):
        raise HTTPException(status_code=409, detail="A memory with this key already exists")
    try:
        content = svc.normalize_memory_content(payload.content)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    row = AIMemory(
        user_id=user.id,
        memory_key=payload.key,
        content=content,
        category=(payload.category or "preference").strip().lower()[:40],
        source="user",
        is_enabled=payload.is_enabled,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    log_audit_event(db, "ai_memory_created", "ai_memory", user_id=user.id, resource_id=str(row.id))
    return svc.serialize_memory(row)


@router.put("/memory/{memory_id}")
def update_memory(
    memory_id: int,
    payload: MemoryUpdateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = (
        db.query(AIMemory)
        .filter(AIMemory.id == memory_id, AIMemory.user_id == user.id)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Memory not found")
    if payload.content is not None:
        try:
            row.content = svc.normalize_memory_content(payload.content)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
    if payload.category is not None:
        row.category = payload.category.strip().lower()[:40] or "preference"
    if payload.is_enabled is not None:
        row.is_enabled = payload.is_enabled
    db.commit()
    db.refresh(row)
    return svc.serialize_memory(row)


@router.delete("/memory/{memory_id}")
def delete_memory(
    memory_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = (
        db.query(AIMemory)
        .filter(AIMemory.id == memory_id, AIMemory.user_id == user.id)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Memory not found")
    db.delete(row)
    db.commit()
    log_audit_event(db, "ai_memory_deleted", "ai_memory", user_id=user.id, resource_id=str(memory_id))
    return {"deleted_memory_id": memory_id}


@router.get("/memory/export")
def export_memories(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return svc.export_memories(db, user.id)


@router.delete("/memory")
def clear_memories(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    count = db.query(AIMemory).filter(AIMemory.user_id == user.id).delete(synchronize_session=False)
    db.commit()
    log_audit_event(db, "ai_memory_cleared", "ai_memory", user_id=user.id, details={"deleted_count": count})
    return {"deleted_count": count}


# ---------------------------------------------------------------------------
# Visual workflows
# ---------------------------------------------------------------------------


class WorkflowDefinitionRequest(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    description: Optional[str] = Field(default=None, max_length=1000)
    nodes_json: List[Dict[str, Any]] = Field(min_length=1, max_length=svc.MAX_WORKFLOW_NODES)
    edges_json: List[Dict[str, Any]] = Field(default_factory=list, max_length=svc.MAX_WORKFLOW_EDGES)

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Workflow name is too short")
        return cleaned


class WorkflowValidateRequest(BaseModel):
    nodes_json: List[Dict[str, Any]]
    edges_json: List[Dict[str, Any]] = Field(default_factory=list)


class WorkflowUpdateRequest(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=160)
    description: Optional[str] = Field(default=None, max_length=1000)
    nodes_json: Optional[List[Dict[str, Any]]] = None
    edges_json: Optional[List[Dict[str, Any]]] = None


class WorkflowRunRequest(BaseModel):
    timeout_seconds: int = Field(default=300, ge=1, le=3600)
    query: str = Field(min_length=2, max_length=600)


def _serialize_workflow(wf: AIWorkflow) -> Dict[str, Any]:
    return {
        "id": wf.id,
        "name": wf.name,
        "description": wf.description,
        "nodes_json": wf.nodes_json or [],
        "edges_json": wf.edges_json or [],
        "last_run_result": wf.last_run_result or {},
        "created_at": wf.created_at.isoformat(),
        "updated_at": wf.updated_at.isoformat(),
    }


def _get_workflow(db: Session, user_id: int, workflow_id: int) -> AIWorkflow:
    wf = (
        db.query(AIWorkflow)
        .filter(AIWorkflow.id == workflow_id, AIWorkflow.user_id == user_id)
        .first()
    )
    if not wf:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return wf


@router.get("/workflows")
def list_workflows(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(AIWorkflow)
        .filter(AIWorkflow.user_id == user.id)
        .order_by(AIWorkflow.updated_at.desc(), AIWorkflow.id.desc())
        .all()
    )
    return {"workflows": [_serialize_workflow(w) for w in rows], "allowed_node_types": svc.ALLOWED_WORKFLOW_NODES}


@router.post("/workflows/validate")
def validate_workflow(payload: WorkflowValidateRequest, user: User = Depends(get_current_user)):
    try:
        nodes, edges, order = svc.validate_workflow_definition(payload.nodes_json, payload.edges_json)
    except ValueError as exc:
        return {"valid": False, "error": str(exc), "allowed_node_types": svc.ALLOWED_WORKFLOW_NODES}
    return {
        "valid": True,
        "nodes": nodes,
        "edges": edges,
        "execution_order": order,
        "allowed_node_types": svc.ALLOWED_WORKFLOW_NODES,
    }


@router.post("/workflows", status_code=status.HTTP_201_CREATED)
def create_workflow(
    payload: WorkflowDefinitionRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        nodes, edges, order = svc.validate_workflow_definition(payload.nodes_json, payload.edges_json)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    wf = AIWorkflow(
        user_id=user.id,
        name=payload.name,
        description=(payload.description or "").strip() or None,
        nodes_json=nodes,
        edges_json=edges,
        last_run_result={"validation": {"valid": True, "execution_order": order}},
    )
    db.add(wf)
    db.commit()
    db.refresh(wf)
    log_audit_event(db, "workflow_created", "ai_workflow", user_id=user.id, resource_id=str(wf.id))
    return _serialize_workflow(wf)


@router.get("/workflows/{workflow_id}")
def get_workflow(
    workflow_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _serialize_workflow(_get_workflow(db, user.id, workflow_id))


@router.put("/workflows/{workflow_id}")
def update_workflow(
    workflow_id: int,
    payload: WorkflowUpdateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    wf = _get_workflow(db, user.id, workflow_id)
    if payload.name is not None:
        wf.name = payload.name.strip()
    if payload.description is not None:
        wf.description = payload.description.strip() or None
    nodes = payload.nodes_json if payload.nodes_json is not None else (wf.nodes_json or [])
    edges = payload.edges_json if payload.edges_json is not None else (wf.edges_json or [])
    try:
        norm_nodes, norm_edges, order = svc.validate_workflow_definition(nodes, edges)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    wf.nodes_json = norm_nodes
    wf.edges_json = norm_edges
    wf.last_run_result = {"validation": {"valid": True, "execution_order": order}}
    db.commit()
    db.refresh(wf)
    return _serialize_workflow(wf)


@router.delete("/workflows/{workflow_id}")
def delete_workflow(
    workflow_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    wf = _get_workflow(db, user.id, workflow_id)
    db.delete(wf)
    db.commit()
    return {"deleted_workflow_id": workflow_id}


@router.post("/workflows/{workflow_id}/run", status_code=status.HTTP_201_CREATED)
def run_workflow(
    workflow_id: int,
    payload: WorkflowRunRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    wf = _get_workflow(db, user.id, workflow_id)
    try:
        run = svc.execute_validated_workflow(db, user, wf, payload.query, timeout_seconds=payload.timeout_seconds)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    log_audit_event(db, "workflow_run", "workflow_run", user_id=user.id, resource_id=str(run.id))
    return {
        "workflow_id": wf.id,
        **svc.serialize_workflow_run(run),
    }


@router.get("/workflows/{workflow_id}/runs")
def list_workflow_runs(
    workflow_id: int,
    limit: int = Query(default=20, ge=1, le=100),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _get_workflow(db, user.id, workflow_id)
    rows = (
        db.query(WorkflowRun)
        .filter(WorkflowRun.workflow_id == workflow_id, WorkflowRun.user_id == user.id)
        .order_by(WorkflowRun.created_at.desc(), WorkflowRun.id.desc())
        .limit(limit)
        .all()
    )
    return {"runs": [svc.serialize_workflow_run(r) for r in rows]}


@router.get("/workflow-runs/{run_id}")
def get_workflow_run(
    run_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    run = (
        db.query(WorkflowRun)
        .filter(WorkflowRun.id == run_id, WorkflowRun.user_id == user.id)
        .first()
    )
    if not run:
        raise HTTPException(status_code=404, detail="Workflow run not found")
    return svc.serialize_workflow_run(run)


@router.post("/workflow-runs/{run_id}/control")
def control_workflow_run(run_id: int, action: str = Query(pattern="^(cancel|resume)$"),
                         user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    run = db.query(WorkflowRun).filter_by(id=run_id, user_id=user.id).with_for_update().first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    wf = _get_workflow(db, user.id, run.workflow_id)
    try:
        result = svc.control_run(db, user, wf, run, action)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    log_audit_event(db, "workflow_" + action, "workflow_run", user_id=user.id, resource_id=str(run_id))
    return svc.serialize_workflow_run(result)


@router.post("/workflow-runs/{run_id}/replay", status_code=status.HTTP_201_CREATED)
def replay_workflow_run(
    run_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    original = (
        db.query(WorkflowRun)
        .filter(WorkflowRun.id == run_id, WorkflowRun.user_id == user.id)
        .first()
    )
    if not original:
        raise HTTPException(status_code=404, detail="Workflow run not found")
    wf = _get_workflow(db, user.id, original.workflow_id)
    try:
        run = svc.execute_validated_workflow(
            db, user, wf, original.query, replay_of_run_id=original.id
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    log_audit_event(
        db,
        "workflow_replayed",
        "workflow_run",
        user_id=user.id,
        resource_id=str(run.id),
        details={"replay_of_run_id": original.id},
    )
    return {"replay_of_run_id": original.id, **svc.serialize_workflow_run(run)}


# ---------------------------------------------------------------------------
# Workspace document versions
# ---------------------------------------------------------------------------


def _owned_workspace_doc(db: Session, user_id: int, doc_id: int) -> WorkspaceDocument:
    doc = (
        db.query(WorkspaceDocument)
        .filter(WorkspaceDocument.id == doc_id, WorkspaceDocument.user_id == user_id)
        .first()
    )
    if not doc:
        raise HTTPException(status_code=404, detail="Workspace document not found")
    return doc


def _owned_version(db: Session, user_id: int, doc_id: int, version_number: int) -> DocumentVersion:
    row = (
        db.query(DocumentVersion)
        .filter(
            DocumentVersion.document_id == doc_id,
            DocumentVersion.user_id == user_id,
            DocumentVersion.version_number == version_number,
        )
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Document version not found")
    return row


@router.get("/documents/workspace/{doc_id}/versions")
def list_document_versions(
    doc_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    doc = _owned_workspace_doc(db, user.id, doc_id)
    rows = (
        db.query(DocumentVersion)
        .filter(DocumentVersion.document_id == doc.id, DocumentVersion.user_id == user.id)
        .order_by(DocumentVersion.version_number.desc())
        .all()
    )
    if not rows:
        svc.snapshot_workspace_document(db, doc, "Initial snapshot")
        db.commit()
        rows = (
            db.query(DocumentVersion)
            .filter(DocumentVersion.document_id == doc.id, DocumentVersion.user_id == user.id)
            .order_by(DocumentVersion.version_number.desc())
            .all()
        )
    return {
        "document_id": doc.id,
        "current_version": doc.version,
        "versions": [svc.serialize_document_version(r) for r in rows],
    }


@router.get("/documents/workspace/{doc_id}/versions/compare")
def compare_document_versions_endpoint(
    doc_id: int,
    left: int = Query(ge=1),
    right: int = Query(ge=1),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _owned_workspace_doc(db, user.id, doc_id)
    left_row = _owned_version(db, user.id, doc_id, left)
    right_row = _owned_version(db, user.id, doc_id, right)
    return svc.compare_document_versions(left_row, right_row)


@router.post("/documents/workspace/{doc_id}/versions/{version_number}/restore")
def restore_document_version(
    doc_id: int,
    version_number: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    doc = _owned_workspace_doc(db, user.id, doc_id)
    old = _owned_version(db, user.id, doc_id, version_number)
    svc.snapshot_workspace_document(db, doc, "Snapshot before restore")
    doc.title = old.title
    doc.doc_kind = old.doc_kind
    doc.content_json = old.content_json or {}
    doc.version += 1
    svc.snapshot_workspace_document(db, doc, f"Restored from version {version_number}")
    db.commit()
    db.refresh(doc)
    log_audit_event(
        db,
        "document_version_restored",
        "workspace_document",
        user_id=user.id,
        resource_id=str(doc.id),
        details={"restored_from": version_number, "new_version": doc.version},
    )
    return {
        "id": doc.id,
        "title": doc.title,
        "doc_kind": doc.doc_kind,
        "content_json": doc.content_json,
        "version": doc.version,
        "restored_from": version_number,
    }


# ---------------------------------------------------------------------------
# OCR evidence / editable field mapping
# ---------------------------------------------------------------------------


def _owned_uploaded_doc(db: Session, user_id: int, doc_id: int) -> UploadedDocument:
    doc = (
        db.query(UploadedDocument)
        .filter(UploadedDocument.id == doc_id, UploadedDocument.user_id == user_id)
        .first()
    )
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


class OcrFieldsUpdateRequest(BaseModel):
    fields: Dict[str, Any] = Field(default_factory=dict)
    notes: Optional[str] = Field(default=None, max_length=500)


@router.get("/documents/{doc_id}/ocr-evidence")
def get_ocr_evidence(
    doc_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return svc.serialize_ocr_evidence(_owned_uploaded_doc(db, user.id, doc_id))


@router.put("/documents/{doc_id}/fields")
def update_ocr_fields(
    doc_id: int,
    payload: OcrFieldsUpdateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    doc = _owned_uploaded_doc(db, user.id, doc_id)
    if not doc.extraction:
        fieldless = DocumentExtraction(
            document_id=doc.id,
            extraction_method="manual_mapping",
            extracted_text_redacted="",
            detected_fields={},
            redaction_applied=True,
            ocr_available=False,
            user_confirmed=False,
        )
        db.add(fieldless)
        db.flush()
        doc.extraction = fieldless
    try:
        cleaned = svc.normalize_extracted_fields(payload.fields)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    doc.extraction.detected_fields = cleaned
    if payload.notes is not None:
        doc.extraction.notes = payload.notes.strip()[:500] or None
    # Edits always require the citizen to confirm the mapped values again.
    doc.extraction.user_confirmed = False
    db.commit()
    db.refresh(doc)
    log_audit_event(
        db,
        "ocr_fields_mapped",
        "uploaded_document",
        user_id=user.id,
        resource_id=str(doc.id),
        details={"field_count": len(cleaned)},
    )
    return svc.serialize_ocr_evidence(doc)


# ---------------------------------------------------------------------------
# Smart alerts and business insights
# ---------------------------------------------------------------------------


@router.get("/alerts")
def get_smart_alerts(
    horizon_days: int = Query(default=90, ge=1, le=365),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    alerts = svc.build_smart_alerts(db, user.id, horizon_days=horizon_days)
    return {
        "horizon_days": horizon_days,
        "count": len(alerts),
        "counts": {
            "critical": sum(1 for a in alerts if a["severity"] == "critical"),
            "warning": sum(1 for a in alerts if a["severity"] == "warning"),
            "info": sum(1 for a in alerts if a["severity"] == "info"),
        },
        "alerts": alerts,
    }


class BankLine(BaseModel):
    day: date
    amount: Decimal = Field(max_digits=14, decimal_places=2, allow_inf_nan=False)


class BankReview(BaseModel):
    start: date
    end: date
    opening: Decimal = Field(max_digits=14, decimal_places=2)
    lines: List[BankLine] = Field(min_length=1, max_length=500)
    inflow_change: int = Field(default=0, ge=-100, le=500)
    outflow_change: int = Field(default=0, ge=-100, le=500)


@router.post("/business/reconcile")
def reconcile(payload: BankReview, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not 0 <= (payload.end - payload.start).days <= 365 or any(
        not payload.start <= line.day <= payload.end or not line.amount for line in payload.lines
    ):
        raise HTTPException(422, "Use a period up to 366 days and nonzero amounts within it")
    return svc.reconcile_cash(db, user.id, payload)


@router.get("/business/insights")
def get_business_insights(
    forecast_months: int = Query(default=6, ge=1, le=12),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return svc.build_business_insights(db, user.id, forecast_months=forecast_months)

# ---------------------------------------------------------------------------
# Combined deterministic evaluation (historical 250 + v6 RC2 250 = 500)
# ---------------------------------------------------------------------------


@router.post("/eval/run-500")
def run_eval_500_endpoint(
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    historical = run_eval_250_suite(db)
    rc2 = run_eval_250_rc2_suite(db)
    total = historical["total_cases"] + rc2["total_cases"]
    passed = historical["passed_cases"] + rc2["passed_cases"]
    result = {
        "run_uuid": uuid.uuid4().hex,
        "evaluation_mode": "DETERMINISTIC_500_COMBINED",
        "total_cases": total,
        "passed_cases": passed,
        "failed_cases": total - passed,
        "duration_ms": int(rc2.get("duration_ms") or 0),
        "suites": {
            "v5_historical_250": {k: v for k, v in historical.items() if k != "cases"},
            "v6_rc2_250": {k: v for k, v in rc2.items() if k != "cases"},
        },
        "sample_failures": (
            (historical.get("sample_failures") or [])[:5]
            + (rc2.get("sample_failures") or [])[:5]
        ),
    }
    log_audit_event(
        db,
        "eval_500_run",
        "evaluation",
        user_id=admin.id,
        details={"passed": passed, "total": total},
    )
    return result
