"""Phase 3 Pro Routes: Business Suite Pro, Doc Intelligence Pro, Career/RTI Studio, Security Pro & Developer Platform."""
from datetime import datetime, timezone
import hashlib
import secrets
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from fastapi.responses import Response
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.db.session import get_db
from app.models import (
    APIKey,
    BusinessLedgerEntry,
    CitizenCommunication,
    DigitalForm,
    SecurityIncident,
    SecuritySession,
    User,
    UserTwoFactor,
    WebhookSubscription,
)
from app.security.auth import get_current_user, log_audit_event
from app.security.rate_limit import enforce_rate_limit
from app.services.live_research import validate_safe_outbound_url
from app.services.phase3_business import (
    analyze_business_feasibility,
    build_profit_loss_and_balance_sheet,
    calculate_financial_calculators,
    export_business_workbook_xlsx,
    generate_sample_invoice_pdf,
    simulate_business_scenarios,
)
from app.services.phase3_career_security import (
    CAREER_PROGRAMS_DIRECTORY,
    EXAM_CALENDAR_INFO,
    build_interview_practice,
    build_resume_and_cover_letter,
    build_rti_draft,
    create_scoped_api_key,
    export_user_privacy_bundle,
    setup_user_totp,
    verify_and_enable_totp,
)
from app.services.phase3_docs import (
    compare_text_documents,
    extract_pdf_tables,
    inspect_document_metadata_and_duplicates,
    rotate_pdf_bytes,
    rows_to_xlsx_bytes,
)

router = APIRouter(tags=["phase3-pro-suites"])
settings = get_settings()


# --- BUSINESS SUITE PRO ---

class FeasibilityRequest(BaseModel):
    monthly_revenue_inr: float = Field(ge=0)
    monthly_cost_inr: float = Field(ge=0)
    initial_capital_inr: float = Field(gt=0)
    own_contribution_inr: float = Field(ge=0)
    has_udyam: bool = False


class ScenarioRequest(BaseModel):
    base_revenue_inr: float = Field(ge=0)
    base_cost_inr: float = Field(ge=0)
    fixed_emi_inr: float = Field(ge=0)


class FinancialCalcRequest(BaseModel):
    calc_type: str = Field(pattern="^(gst|savings_fd_rd|loan_affordability|personal_budget|tax_estimate)$")
    params: Dict[str, Any] = Field(default_factory=dict)


class PLBalanceRequest(BaseModel):
    title: str = "JanSeva MSME Plan"
    revenue_inr: float = 180000
    cogs_inr: float = 95000
    operating_expenses_inr: float = 42000
    interest_inr: float = 6000
    cash_inr: float = 65000
    inventory_inr: float = 45000
    fixed_assets_inr: float = 240000
    loans_payable_inr: float = 180000
    accounts_payable_inr: float = 25000


class LedgerEntryCreate(BaseModel):
    entry_type: str = Field(pattern="^(REVENUE|EXPENSE|INVENTORY|CUSTOMER_RECEIVABLE)$")
    category: str = Field(min_length=1, max_length=80)
    party_or_item: str = Field(min_length=1, max_length=200)
    amount_inr: float = Field(gt=0, le=999999999999.99, allow_inf_nan=False)
    quantity: float = 1.0
    entry_date: str = Field(min_length=8, max_length=20)
    notes: Optional[str] = None


class InvoiceRequest(BaseModel):
    doc_kind: str = Field(default="INVOICE", pattern="^(INVOICE|QUOTATION)$")
    seller_name: str
    buyer_name: str
    invoice_number: str = "INV-2026-001"
    gst_rate_pct: float = 18.0
    items: List[Dict[str, Any]] = Field(default_factory=lambda: [{"name": "Sample Baked Goods Box", "qty": 10, "unit_price": 450}])


@router.post("/api/business-pro/feasibility")
def run_feasibility(payload: FeasibilityRequest):
    return analyze_business_feasibility(**payload.model_dump())


@router.post("/api/business-pro/scenarios")
def run_scenarios(payload: ScenarioRequest):
    return simulate_business_scenarios(**payload.model_dump())


@router.post("/api/business-pro/calculator")
def run_financial_calc(payload: FinancialCalcRequest):
    return calculate_financial_calculators(payload.calc_type, payload.params)


@router.post("/api/business-pro/statements")
def run_pl_balance_sheet(payload: PLBalanceRequest):
    return build_profit_loss_and_balance_sheet(
        payload.revenue_inr,
        payload.cogs_inr,
        payload.operating_expenses_inr,
        payload.interest_inr,
        payload.cash_inr,
        payload.inventory_inr,
        payload.fixed_assets_inr,
        payload.loans_payable_inr,
        payload.accounts_payable_inr,
    )


@router.post("/api/business-pro/export-xlsx")
def export_xlsx(payload: PLBalanceRequest):
    pl_bs = build_profit_loss_and_balance_sheet(
        payload.revenue_inr,
        payload.cogs_inr,
        payload.operating_expenses_inr,
        payload.interest_inr,
        payload.cash_inr,
        payload.inventory_inr,
        payload.fixed_assets_inr,
        payload.loans_payable_inr,
        payload.accounts_payable_inr,
    )
    scen = simulate_business_scenarios(payload.revenue_inr, payload.cogs_inr + payload.operating_expenses_inr, payload.interest_inr)
    raw = export_business_workbook_xlsx(payload.title, pl_bs, scen)
    return Response(
        content=raw,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="janseva_business_model.xlsx"'},
    )


@router.post("/api/business-pro/sample-invoice-pdf")
def generate_invoice_pdf(payload: InvoiceRequest):
    pdf_bytes = generate_sample_invoice_pdf(
        payload.doc_kind, payload.seller_name, payload.buyer_name, payload.invoice_number, payload.items, payload.gst_rate_pct
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="sample_{payload.doc_kind.lower()}.pdf"'},
    )


@router.get("/api/business-pro/ledger")
def list_ledger(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(BusinessLedgerEntry).filter(BusinessLedgerEntry.user_id == user.id).order_by(BusinessLedgerEntry.id.desc()).all()
    revenue = sum(r.amount_inr for r in rows if r.entry_type == "REVENUE")
    expense = sum(r.amount_inr for r in rows if r.entry_type == "EXPENSE")
    receivables = sum(r.amount_inr for r in rows if r.entry_type == "CUSTOMER_RECEIVABLE")
    inventory_val = sum(r.amount_inr for r in rows if r.entry_type == "INVENTORY")
    return {
        "summary": {
            "total_revenue_inr": round(revenue, 2),
            "total_expense_inr": round(expense, 2),
            "net_cash_ledger_inr": round(revenue - expense, 2),
            "customer_receivables_inr": round(receivables, 2),
            "inventory_value_inr": round(inventory_val, 2),
        },
        "entries": [
            {
                "id": r.id,
                "entry_type": r.entry_type,
                "category": r.category,
                "party_or_item": r.party_or_item,
                "amount_inr": r.amount_inr,
                "quantity": r.quantity,
                "entry_date": r.entry_date,
                "notes": r.notes,
            }
            for r in rows
        ],
    }


@router.post("/api/business-pro/ledger", status_code=status.HTTP_201_CREATED)
def add_ledger_entry(payload: LedgerEntryCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rec = BusinessLedgerEntry(user_id=user.id, **payload.model_dump())
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return {"id": rec.id, "entry_type": rec.entry_type, "amount_inr": rec.amount_inr}


@router.delete("/api/business-pro/ledger/{entry_id}")
def delete_ledger_entry(entry_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rec = db.query(BusinessLedgerEntry).filter(BusinessLedgerEntry.id == entry_id, BusinessLedgerEntry.user_id == user.id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Ledger entry not found")
    db.delete(rec)
    db.commit()
    return {"status": "deleted"}


# --- DOCUMENT INTELLIGENCE PRO ---

class TextCompareRequest(BaseModel):
    text_a: str
    text_b: str
    label_a: str = "Document A"
    label_b: str = "Document B"


class DigitalFormCreate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    form_schema: List[Dict[str, Any]] = Field(default_factory=list)
    submission_json: Dict[str, Any] = Field(default_factory=dict)


@router.post("/api/docs-pro/compare")
def diff_documents(payload: TextCompareRequest, user: User = Depends(get_current_user)):
    return compare_text_documents(payload.text_a, payload.text_b, payload.label_a, payload.label_b)


@router.post("/api/docs-pro/extract-tables")
async def pdf_extract_tables(request: Request, file: UploadFile = File(...), user: User = Depends(get_current_user)):
    enforce_rate_limit(request, "pdf_tools", settings.RATE_LIMIT_TOOLS_PER_MIN, account_key=user.id)
    raw = await file.read()
    return extract_pdf_tables(raw)


@router.post("/api/docs-pro/rotate-pdf")
async def pdf_rotate(request: Request, file: UploadFile = File(...), angle: int = Form(default=90), user: User = Depends(get_current_user)):
    enforce_rate_limit(request, "pdf_tools", settings.RATE_LIMIT_TOOLS_PER_MIN, account_key=user.id)
    raw = await file.read()
    out = rotate_pdf_bytes(raw, angle=angle)
    return Response(content=out, media_type="application/pdf", headers={"Content-Disposition": 'attachment; filename="rotated.pdf"'})


@router.get("/api/docs-pro/inspect-vault")
def inspect_vault_duplicates_and_metadata(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return inspect_document_metadata_and_duplicates(db, user)


@router.get("/api/docs-pro/digital-forms")
def list_digital_forms(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(DigitalForm).filter(DigitalForm.user_id == user.id).order_by(DigitalForm.updated_at.desc()).all()
    return [{"id": f.id, "title": f.title, "schema_json": f.schema_json, "submission_json": f.submission_json} for f in rows]


@router.post("/api/docs-pro/digital-forms", status_code=status.HTTP_201_CREATED)
def create_digital_form(payload: DigitalFormCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rec = DigitalForm(
        user_id=user.id,
        title=payload.title,
        schema_json=payload.form_schema,
        submission_json=payload.submission_json,
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return {"id": rec.id, "title": rec.title}


# --- CAREER, EDUCATION & RTI / COMMUNICATION STUDIO ---

class ResumeBuilderRequest(BaseModel):
    full_name: str
    location: str = "Pune, Maharashtra"
    education: str
    skills: List[str] = Field(default_factory=list)
    experience_summary: str
    target_role: str


class RTIDraftRequest(BaseModel):
    comm_type: str = Field(default="RTI", pattern="^(RTI|GRIEVANCE|LETTER)$")
    authority_name: str
    subject: str
    applicant_name: str
    applicant_address: str = "Not disclosed"
    queries: List[str] = Field(default_factory=lambda: ["Status and official timeline of the application reference."])
    language: str = "en"


@router.get("/api/career/programs")
def list_career_and_exam_resources():
    return {"programs": CAREER_PROGRAMS_DIRECTORY, "exams": EXAM_CALENDAR_INFO}


@router.post("/api/career/resume-builder")
def generate_resume(payload: ResumeBuilderRequest, user: User = Depends(get_current_user)):
    return build_resume_and_cover_letter(**payload.model_dump())


@router.post("/api/career/interview-prep")
def generate_interview_prep(target_role: str = "Small Business / Public Sector Associate"):
    return build_interview_practice(target_role)


@router.get("/api/communication/records")
def list_communications(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(CitizenCommunication).filter(CitizenCommunication.user_id == user.id).order_by(CitizenCommunication.created_at.desc()).all()
    return [
        {
            "id": r.id,
            "comm_type": r.comm_type,
            "authority_name": r.authority_name,
            "subject": r.subject,
            "body_text": r.body_text,
            "language": r.language,
            "status": r.status,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]


@router.post("/api/communication/draft", status_code=status.HTTP_201_CREATED)
def create_rti_or_letter_draft(payload: RTIDraftRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    body = build_rti_draft(
        payload.authority_name, payload.subject, payload.applicant_name, payload.applicant_address, payload.queries, payload.language
    )
    rec = CitizenCommunication(
        user_id=user.id,
        comm_type=payload.comm_type,
        authority_name=payload.authority_name,
        subject=payload.subject,
        body_text=body,
        language=payload.language,
        status="DRAFT",
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return {"id": rec.id, "comm_type": rec.comm_type, "body_text": body}


# --- SECURITY PRO, SESSIONS, 2FA, PRIVACY & DEVELOPER PLATFORM ---

class TotpVerifyRequest(BaseModel):
    code: str = Field(min_length=6, max_length=8)


class IncidentCreateRequest(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    category: str = "SUSPICIOUS_MESSAGE"
    severity: str = "MEDIUM"
    description: str = Field(min_length=5)


class APIKeyCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=140)
    scopes: List[str] = Field(default_factory=lambda: ["read:schemes"])


class WebhookCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=140)
    target_url: str
    event_types: List[str] = Field(default_factory=lambda: ["scheme.updated"])


@router.get("/api/security/overview")
def security_center_overview(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    tf = db.query(UserTwoFactor).filter(UserTwoFactor.user_id == user.id).first()
    sessions = db.query(SecuritySession).filter(SecuritySession.user_id == user.id).order_by(SecuritySession.created_at.desc()).all()
    incidents = db.query(SecurityIncident).filter(SecurityIncident.user_id == user.id).order_by(SecurityIncident.created_at.desc()).all()
    return {
        "two_factor_enabled": bool(tf and tf.is_enabled),
        "sessions": [
            {"id": s.id, "session_jti": s.session_jti, "ip_address": s.ip_address, "is_revoked": s.is_revoked, "created_at": s.created_at.isoformat()}
            for s in sessions
        ],
        "incidents": [
            {"id": i.id, "title": i.title, "category": i.category, "severity": i.severity, "status": i.status, "created_at": i.created_at.isoformat()}
            for i in incidents
        ],
    }


@router.post("/api/security/2fa/setup")
def initiate_totp_2fa(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return setup_user_totp(db, user)


@router.post("/api/security/2fa/verify")
def confirm_totp_2fa(payload: TotpVerifyRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    res = verify_and_enable_totp(db, user, payload.code)
    if not res.get("ok"):
        raise HTTPException(status_code=400, detail=res.get("detail", "Verification failed"))
    log_audit_event(db, "enable_2fa", "user", user_id=user.id)
    return res


@router.post("/api/security/sessions/register")
def register_session_record(request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    jti = f"sess_{secrets.token_hex(8)}"
    rec = SecuritySession(
        user_id=user.id,
        session_jti=jti,
        user_agent=(request.headers.get("user-agent") or "browser")[:200],
        ip_address=request.client.host if request.client else "local",
    )
    db.add(rec)
    db.commit()
    return {"id": rec.id, "session_jti": rec.session_jti}


@router.post("/api/security/sessions/{sess_id}/revoke")
def revoke_session_record(sess_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rec = db.query(SecuritySession).filter(SecuritySession.id == sess_id, SecuritySession.user_id == user.id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Session not found")
    rec.is_revoked = True
    db.commit()
    return {"id": rec.id, "is_revoked": True}


@router.post("/api/security/incidents", status_code=status.HTTP_201_CREATED)
def log_security_incident(payload: IncidentCreateRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rec = SecurityIncident(user_id=user.id, **payload.model_dump())
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return {"id": rec.id, "status": rec.status}


@router.get("/api/security/privacy-export")
def privacy_export(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return export_user_privacy_bundle(db, user)


@router.get("/api/developer/keys")
def list_api_keys(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(APIKey).filter(APIKey.user_id == user.id).order_by(APIKey.created_at.desc()).all()
    return [
        {"id": k.id, "name": k.name, "key_prefix": k.key_prefix, "scopes": k.scopes, "is_active": k.is_active, "created_at": k.created_at.isoformat()}
        for k in rows
    ]


@router.post("/api/developer/keys", status_code=status.HTTP_201_CREATED)
def create_api_key(payload: APIKeyCreateRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    res = create_scoped_api_key(db, user, payload.name, payload.scopes)
    log_audit_event(db, "create_api_key", "api_key", user_id=user.id, resource_id=str(res["id"]))
    return res


@router.delete("/api/developer/keys/{key_id}")
def revoke_api_key(key_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    k = db.query(APIKey).filter(APIKey.id == key_id, APIKey.user_id == user.id).first()
    if not k:
        raise HTTPException(status_code=404, detail="API key not found")
    k.is_active = False
    db.commit()
    return {"id": k.id, "is_active": False}


@router.get("/api/developer/webhooks")
def list_webhooks(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(WebhookSubscription).filter(WebhookSubscription.user_id == user.id).all()
    return [
        {"id": w.id, "name": w.name, "target_url": w.target_url, "event_types": w.event_types, "is_active": w.is_active}
        for w in rows
    ]


@router.post("/api/developer/webhooks", status_code=status.HTTP_201_CREATED)
def create_webhook(payload: WebhookCreateRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    safe, reason = validate_safe_outbound_url(payload.target_url)
    if not safe:
        raise HTTPException(status_code=400, detail=f"Webhook target blocked by SSRF policy: {reason}")
    wh = WebhookSubscription(user_id=user.id, name=payload.name.strip(), target_url=payload.target_url, event_types=payload.event_types)
    db.add(wh)
    db.commit()
    db.refresh(wh)
    return {"id": wh.id, "name": wh.name, "target_url": wh.target_url}
