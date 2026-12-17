"""Phase 5 Enterprise API Routes: Tax/Finance, True PDF Redaction, Word/Spreadsheet Editors, Persistent Jobs, 25 Agents, Claim Validation, 250-Case Eval & MCP Registry."""

from typing import Any, Literal

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import Response
from pydantic import BaseModel, Field, field_validator
from pypdf.errors import PdfReadError
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models import (
    BackgroundJob,
    DocumentChecklist,
    DocumentShare,
    User,
    WorkspaceDocument,
)
from app.security.auth import get_current_user, log_audit_event, require_admin
from app.security.rate_limit import enforce_rate_limit
from app.services.reports import generate_pdf_report
from app.services.v4_office_ai import (
    export_markdown_to_docx_bytes,
    export_safe_csv_bytes,
)
from app.services.v5_services import (
    AGENT_CAPABILITY_REGISTRY,
    calculate_debt_prepayment_plan,
    calculate_fd_rd_compound,
    calculate_gst_breakdown,
    calculate_tax_regime_comparison,
    enqueue_background_job,
    evaluate_spreadsheet_grid,
    recover_interrupted_jobs,
    redact_pdf_true_content,
    run_background_job_bounded,
    run_eval_250_suite,
    validate_ai_claim,
    validate_grid,
)
from app.tools.mcp_stdio_server import list_registered_mcp_tools

router = APIRouter(prefix="/api/v5", tags=["v5-enterprise"])


# --- 1. TAX & FINANCE CALCULATORS ---


class TaxCompareRequest(BaseModel):
    annual_gross_income_inr: float = Field(ge=0)
    deductions_80c_80d_inr: float = Field(default=0.0, ge=0)
    hra_or_home_loan_deduction_inr: float = Field(default=0.0, ge=0)
    is_salaried: bool = True
    assessment_year: Literal["AY 2026-27 (FY 2025-26 ref)"] = (
        "AY 2026-27 (FY 2025-26 ref)"
    )


class GstCalcRequest(BaseModel):
    amount_inr: float = Field(ge=0)
    gst_rate_percent: float = Field(default=18.0, ge=0, le=100)
    is_inclusive: bool = False
    is_interstate: bool = False


class DepositCalcRequest(BaseModel):
    calc_kind: str = Field(pattern="^(FD|RD|SIMPLE_INTEREST|COMPOUND_INTEREST)$")
    principal_or_monthly_inr: float = Field(gt=0)
    annual_rate_percent: float = Field(ge=0, le=100)
    months: int = Field(ge=1, le=600)
    compounding_per_year: int = Field(default=4, ge=1, le=12)


class DebtPrepaymentRequest(BaseModel):
    outstanding_inr: float = Field(gt=0)
    annual_rate_percent: float = Field(ge=0, le=100)
    monthly_emi_inr: float = Field(gt=0)
    extra_monthly_inr: float = Field(default=0.0, ge=0)


@router.post("/finance/tax-compare")
def tax_compare(payload: TaxCompareRequest):
    return calculate_tax_regime_comparison(**payload.model_dump())


@router.post("/finance/gst")
def gst_breakdown(payload: GstCalcRequest):
    return calculate_gst_breakdown(**payload.model_dump())


@router.post("/finance/deposits")
def deposit_calc(payload: DepositCalcRequest):
    return calculate_fd_rd_compound(**payload.model_dump())


@router.post("/finance/debt-prepayment")
def debt_prepay(payload: DebtPrepaymentRequest):
    return calculate_debt_prepayment_plan(**payload.model_dump())


# --- 2. TRUE CONTENT-REMOVING PDF REDACTION ---


@router.post("/office/redact-pdf")
async def redact_pdf_endpoint(
    request: Request,
    file: UploadFile = File(...),
    custom_terms: str = Form(""),
    redact_id_patterns: bool = Form(True),
    redact_contact: bool = Form(False),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    enforce_rate_limit(request, account_key=user.id, scope="v5_redact_pdf", limit=20)
    raw = await file.read(5 * 1024 * 1024 + 1)
    if len(raw) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="PDF file exceeds 5 MB limit.")
    terms = [t.strip() for t in custom_terms.split(",") if t.strip()]
    try:
        res = redact_pdf_true_content(raw, terms, redact_id_patterns, redact_contact)
    except (ValueError, OSError, PdfReadError) as exc:
        raise HTTPException(422, "Cannot process this PDF") from exc
    if terms and not res["verified_zero_recoverable_custom_terms"]:
        raise HTTPException(422, "A requested term remains in the output")
    log_audit_event(
        db,
        "true_pdf_redaction",
        "office_pdf",
        user_id=user.id,
        details={
            "redactions": res["redactions_applied"],
            "verified_clean": res["verified_zero_recoverable_custom_terms"],
        },
    )
    return Response(
        content=res["pdf_bytes"],
        media_type="application/pdf",
        headers={
            "Content-Disposition": 'attachment; filename="janseva_redacted_clean.pdf"',
            "X-Redactions-Applied": str(res["redactions_applied"]),
            "X-Verified-Zero-Recoverable": str(
                res["verified_zero_recoverable_custom_terms"]
            ).lower(),
        },
    )


# --- 3. LIGHTWEIGHT WORD & SPREADSHEET EDITORS ---


class WorkspaceDocPayload(BaseModel):
    doc_kind: str = Field(pattern="^(WORD_DOC|SPREADSHEET)$")
    title: str = Field(min_length=2, max_length=220)
    content_json: dict[str, Any] = Field(default_factory=dict)

    @field_validator("content_json")
    @classmethod
    def validate_content(cls, content):
        if "grid" in content:
            validate_grid(content["grid"])
        for key in ("markdown", "text"):
            if key in content and (
                not isinstance(content[key], str) or len(content[key]) > 500000
            ):
                raise ValueError("Invalid or oversized document")
        return content


class SheetEvalRequest(BaseModel):
    grid: list[list[Any]]

    @field_validator("grid")
    @classmethod
    def check_cells(cls, grid):
        validate_grid(grid)
        return grid


def _documents(db: Session, user: User, edit: bool = False):
    grants = db.query(DocumentShare.id).filter(
        DocumentShare.owner_id == WorkspaceDocument.user_id,
        DocumentShare.resource_id == WorkspaceDocument.id,
        DocumentShare.resource_type == "WORKSPACE_DOC",
        DocumentShare.recipient_id == user.id,
        DocumentShare.target_email == user.email.lower(),
        DocumentShare.is_revoked.is_(False),
        or_(DocumentShare.expires_at.is_(None), DocumentShare.expires_at > func.now()),
    )
    if edit:
        grants = grants.filter(DocumentShare.permission == "EDIT")
    return db.query(WorkspaceDocument).filter(
        or_(WorkspaceDocument.user_id == user.id, grants.exists())
    )


@router.get("/workspace-docs")
def list_workspace_docs(
    user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    editable = {
        doc_id
        for (doc_id,) in _documents(db, user, edit=True).with_entities(
            WorkspaceDocument.id
        )
    }
    rows = _documents(db, user).order_by(WorkspaceDocument.updated_at.desc()).all()
    return [
        {
            "permission": "OWNER"
            if r.user_id == user.id
            else "EDIT"
            if r.id in editable
            else "READ_ONLY",
            "id": r.id,
            "doc_kind": r.doc_kind,
            "title": r.title,
            "content_json": r.content_json,
            "version": r.version,
            "updated_at": r.updated_at.isoformat(),
        }
        for r in rows
    ]


@router.post("/workspace-docs", status_code=201)
def create_workspace_doc(
    payload: WorkspaceDocPayload,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = WorkspaceDocument(
        user_id=user.id,
        doc_kind=payload.doc_kind,
        title=payload.title,
        content_json=payload.content_json,
        version=1,
    )
    db.add(row)
    db.flush()
    from app.services.v6_ai_services import snapshot_workspace_document

    snapshot_workspace_document(db, row, "Initial version")
    db.commit()
    db.refresh(row)
    return {
        "id": row.id,
        "doc_kind": row.doc_kind,
        "title": row.title,
        "version": row.version,
        "content_json": row.content_json,
    }


@router.put("/workspace-docs/{doc_id}")
def update_workspace_doc(
    doc_id: int,
    payload: WorkspaceDocPayload,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = _documents(db, user, edit=True).filter(WorkspaceDocument.id == doc_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Workspace document not found")
    if payload.doc_kind != row.doc_kind:
        raise HTTPException(409, "Document kind cannot be changed")
    from app.services.v6_ai_services import snapshot_workspace_document

    snapshot_workspace_document(db, row, "Version before update")
    row.title = payload.title
    row.content_json = payload.content_json
    row.version += 1
    snapshot_workspace_document(db, row, "Saved edit")
    db.commit()
    db.refresh(row)
    return {
        "id": row.id,
        "title": row.title,
        "version": row.version,
        "content_json": row.content_json,
    }


@router.get("/workspace-docs/{doc_id}/export")
def export_workspace_doc(
    doc_id: int,
    fmt: str = "docx",
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    row = _documents(db, user).filter(WorkspaceDocument.id == doc_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Workspace document not found")
    if row.doc_kind == "WORD_DOC":
        md = str(
            row.content_json.get("markdown")
            or row.content_json.get("text")
            or row.title
        )
        if fmt == "pdf":
            path = generate_pdf_report(
                f"doc_{row.id}.pdf",
                row.title,
                "workspace_doc",
                user.full_name,
                [{"heading": row.title, "text": md}],
                [],
                "en",
            )
            return Response(
                content=path.read_bytes(),
                media_type="application/pdf",
                headers={
                    "Content-Disposition": f'attachment; filename="workspace_{row.id}.pdf"'
                },
            )
        docx_bytes = export_markdown_to_docx_bytes(row.title, md)
        return Response(
            content=docx_bytes,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={
                "Content-Disposition": f'attachment; filename="workspace_{row.id}.docx"'
            },
        )
    # SPREADSHEET -> evaluated formula-safe CSV
    raw_grid = row.content_json.get("grid") or [[]]
    eval_grid = evaluate_spreadsheet_grid(raw_grid)
    headers = (
        [f"Col_{i + 1}" for i in range(len(eval_grid[0]))] if eval_grid else ["Col_1"]
    )
    csv_bytes = export_safe_csv_bytes([headers, *eval_grid])
    return Response(
        content=csv_bytes,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="sheet_{row.id}.csv"'},
    )


@router.post("/spreadsheet/evaluate")
def eval_sheet_endpoint(
    payload: SheetEvalRequest, user: User = Depends(get_current_user)
):
    return {"evaluated_grid": evaluate_spreadsheet_grid(payload.grid)}


# --- 4. WORKSPACE RESOURCE SHARING (PART 45) ---


class ShareCreateRequest(BaseModel):
    target_email: str = Field(min_length=4, max_length=200)
    resource_type: str = Field(pattern="^(WORKSPACE_DOC|CHECKLIST)$")
    resource_id: int = Field(gt=0)
    permission: str = Field(default="READ_ONLY", pattern="^(READ_ONLY|EDIT)$")


@router.get("/shares")
def list_shares(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(DocumentShare)
        .filter(DocumentShare.owner_id == user.id)
        .order_by(DocumentShare.created_at.desc())
        .all()
    )
    return [
        {
            "id": r.id,
            "target_email": r.target_email,
            "resource_type": r.resource_type,
            "resource_id": r.resource_id,
            "permission": r.permission,
            "is_revoked": r.is_revoked,
        }
        for r in rows
    ]


@router.post("/shares", status_code=201)
def create_share(
    payload: ShareCreateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    model = (
        WorkspaceDocument
        if payload.resource_type == "WORKSPACE_DOC"
        else DocumentChecklist
    )
    if (
        not db.query(model.id)
        .filter(model.id == payload.resource_id, model.user_id == user.id)
        .first()
    ):
        raise HTTPException(status_code=404, detail="Resource not found")
    email = payload.target_email.strip().lower()
    recipient = (
        db.query(User).filter(User.email == email, User.is_active.is_(True)).first()
    )
    sh = DocumentShare(
        owner_id=user.id,
        recipient_id=recipient.id if recipient else None,
        target_email=email,
        **payload.model_dump(exclude={"target_email"}),
    )
    db.add(sh)
    db.commit()
    db.refresh(sh)
    log_audit_event(
        db,
        "resource_shared",
        payload.resource_type,
        user_id=user.id,
        resource_id=str(sh.id),
    )
    return {
        "id": sh.id,
        "active": bool(sh.recipient_id),
        "permission": sh.permission,
        "target_email": sh.target_email,
        "is_revoked": sh.is_revoked,
    }


@router.post("/shares/{share_id}/revoke")
def revoke_share(
    share_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    sh = (
        db.query(DocumentShare)
        .filter(DocumentShare.id == share_id, DocumentShare.owner_id == user.id)
        .first()
    )
    if not sh:
        raise HTTPException(status_code=404, detail="Share invitation not found")
    sh.is_revoked = True
    db.commit()
    return {"id": sh.id, "is_revoked": True}


# --- 5. PERSISTENT BACKGROUND JOB QUEUE (PART 60) ---


class JobCreateRequest(BaseModel):
    job_type: str = Field(
        pattern="^(VERIFY_CATALOG_INTEGRITY|EVAL_250_BATCH|GENERIC_TASK)$"
    )
    payload_json: dict[str, Any] = Field(default_factory=dict)
    run_immediately: bool = True


@router.get("/jobs")
def list_user_jobs(
    user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    rows = (
        db.query(BackgroundJob)
        .filter(BackgroundJob.user_id == user.id)
        .order_by(BackgroundJob.created_at.desc())
        .limit(30)
        .all()
    )
    return [
        {
            "job_uuid": j.job_uuid,
            "job_type": j.job_type,
            "status": j.status,
            "progress_pct": (j.result_summary or {}).get(
                "progress_pct", 100 if j.status == "COMPLETED" else 0
            ),
            "attempts": j.retry_count,
            "error_summary": j.error_summary,
            "result_json": j.result_summary,
            "created_at": j.created_at.isoformat(),
        }
        for j in rows
    ]


@router.post("/jobs", status_code=201)
def create_job(
    payload: JobCreateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.job_type == "EVAL_250_BATCH":
        require_admin(user)
    job = enqueue_background_job(db, user.id, payload.job_type, payload.payload_json)
    if payload.run_immediately:
        job = run_background_job_bounded(db, job)
    return {
        "job_uuid": job.job_uuid,
        "status": job.status,
        "progress_pct": (job.result_summary or {}).get("progress_pct", 0),
        "attempts": job.retry_count,
        "result_json": job.result_summary,
    }


@router.post("/jobs/{job_uuid}/cancel")
def cancel_job(
    job_uuid: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    job = (
        db.query(BackgroundJob)
        .filter(BackgroundJob.job_uuid == job_uuid, BackgroundJob.user_id == user.id)
        .first()
    )
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.status != "QUEUED":
        raise HTTPException(409, "Only queued jobs can be cancelled")
    changed = (
        db.query(BackgroundJob)
        .filter(BackgroundJob.id == job.id, BackgroundJob.status == "QUEUED")
        .update({"status": "CANCELLED"})
    )
    if not changed:
        raise HTTPException(409, "Job already claimed")
    db.commit()
    return {"job_uuid": job.job_uuid, "status": job.status}


@router.post("/jobs/{job_uuid}/retry")
def retry_job(
    job_uuid: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    job = (
        db.query(BackgroundJob)
        .filter(BackgroundJob.job_uuid == job_uuid, BackgroundJob.user_id == user.id)
        .first()
    )
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.status != "FAILED":
        raise HTTPException(409, "Only failed jobs can be retried")
    job.payload_summary = {
        k: v for k, v in (job.payload_summary or {}).items() if k != "simulate_failure"
    }
    job = run_background_job_bounded(db, job)
    return {
        "job_uuid": job.job_uuid,
        "status": job.status,
        "attempts": job.retry_count,
        "result_json": job.result_summary,
    }


@router.post("/jobs/recover")
def recover_jobs_endpoint(
    user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    count = recover_interrupted_jobs(db, user.id)
    return {"recovered_jobs": count}


# --- 6. 25 AGENTS, CLAIM VALIDATION, MCP REGISTRY & 250-CASE EVAL LAB ---


class ClaimValidateRequest(BaseModel):
    claim_text: str = Field(min_length=4, max_length=2000)


@router.get("/agents/directory")
def get_agents_directory():
    return {
        "total": len(AGENT_CAPABILITY_REGISTRY),
        "agents": AGENT_CAPABILITY_REGISTRY,
    }


@router.post("/ai/validate-claim")
def validate_claim_endpoint(
    payload: ClaimValidateRequest, db: Session = Depends(get_db)
):
    return validate_ai_claim(payload.claim_text, db)


@router.get("/mcp/tools")
def get_mcp_registry():
    tools = list_registered_mcp_tools()
    return {"total_tools": len(tools), "tools": tools}


@router.post("/eval/run-250")
def run_eval_250_endpoint(
    admin: User = Depends(require_admin), db: Session = Depends(get_db)
):
    res = run_eval_250_suite(db)
    log_audit_event(
        db,
        "eval_250_run",
        "evaluation",
        user_id=admin.id,
        details={"passed": res["passed_cases"], "total": res["total_cases"]},
    )
    return res
