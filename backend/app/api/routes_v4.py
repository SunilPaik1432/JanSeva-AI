"""Phase 4 Enterprise API Routes: Agriculture, Finance/Housing/Utilities, ERP, Office Productivity, GraphRAG & 100-Case Eval."""
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from fastapi.responses import Response
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.db.session import get_db
from app.models import (
    DomainEntry,
    ErpAsset,
    ErpEmployee,
    ErpParty,
    ErpProduct,
    ErpTransaction,
    User,
    WorkspaceNoteTask,
)
from app.security.auth import get_current_user, log_audit_event, require_admin
from app.security.rate_limit import enforce_rate_limit
from app.services.model_router import model_router
from app.services.semantic_cache import semantic_cache
from app.services.v4_domains import (
    DISASTER_AND_RURAL_DIRECTORY,
    analyze_bank_statement_text,
    calculate_crop_budget_and_profit,
    calculate_rent_vs_buy_and_solar,
    run_safe_nl_analytics,
)
from app.services.v4_erp import get_erp_dashboard_summary, record_erp_transaction
from app.services.v4_office_ai import (
    PREPARATION_TEMPLATES,
    export_markdown_to_docx_bytes,
    export_safe_csv_bytes,
    graph_rag_and_temporal_search,
    inspect_qr_payload_safety,
    run_eval_100_suite,
)

router = APIRouter(prefix="/api/v4", tags=["v4-enterprise"])
settings = get_settings()


# --- DOMAIN SUITES ---

class CropProfitRequest(BaseModel):
    crop_name: str = Field(min_length=2, max_length=120)
    area_acres: float = Field(gt=0)
    seed_cost_inr: float = Field(ge=0)
    fertilizer_cost_inr: float = Field(ge=0)
    irrigation_labor_cost_inr: float = Field(ge=0)
    expected_yield_quintals: float = Field(ge=0)
    user_assumed_price_per_quintal_inr: float = Field(ge=0)


class BankStatementRequest(BaseModel):
    raw_text: str = Field(min_length=3, max_length=25000)


class HousingSolarCalcRequest(BaseModel):
    calc_kind: str = Field(pattern="^(rent_vs_buy|solar_rooftop)$")
    params: Dict[str, Any] = Field(default_factory=dict)


class DomainEntryCreate(BaseModel):
    domain_type: str = Field(pattern="^(FARM_EXPENSE|FARM_INCOME|UTILITY_BILL|PROPERTY_NOTE|BANK_TX)$")
    title: str = Field(min_length=2, max_length=200)
    category: str = Field(min_length=1, max_length=80)
    amount_inr: float = 0.0
    entry_date: str = Field(min_length=8, max_length=20)
    metadata_json: Dict[str, Any] = Field(default_factory=dict)


@router.post("/domains/agri/profit")
def calc_crop_profit(payload: CropProfitRequest):
    return calculate_crop_budget_and_profit(**payload.model_dump())


@router.post("/domains/bank/analyze-statement")
def analyze_statement(payload: BankStatementRequest, user: User = Depends(get_current_user)):
    return analyze_bank_statement_text(payload.raw_text)


@router.post("/domains/calculator")
def run_domain_calculator(payload: HousingSolarCalcRequest):
    return calculate_rent_vs_buy_and_solar(payload.calc_kind, payload.params)


@router.get("/domains/directories")
def get_public_directories():
    return DISASTER_AND_RURAL_DIRECTORY


@router.get("/domains/entries")
def list_domain_entries(domain_type: Optional[str] = Query(default=None), user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    q = db.query(DomainEntry).filter(DomainEntry.user_id == user.id)
    if domain_type:
        q = q.filter(DomainEntry.domain_type == domain_type)
    rows = q.order_by(DomainEntry.id.desc()).all()
    return [
        {
            "id": r.id,
            "domain_type": r.domain_type,
            "title": r.title,
            "category": r.category,
            "amount_inr": r.amount_inr,
            "entry_date": r.entry_date,
            "metadata_json": r.metadata_json,
        }
        for r in rows
    ]


@router.post("/domains/entries", status_code=status.HTTP_201_CREATED)
def add_domain_entry(payload: DomainEntryCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rec = DomainEntry(user_id=user.id, **payload.model_dump())
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return {"id": rec.id, "domain_type": rec.domain_type}


@router.delete("/domains/entries/{entry_id}")
def delete_domain_entry(entry_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rec = db.query(DomainEntry).filter(DomainEntry.id == entry_id, DomainEntry.user_id == user.id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Domain entry not found")
    db.delete(rec)
    db.commit()
    return {"status": "deleted"}


# --- SMALL-BUSINESS ERP & PRODUCTIVITY ---

class ErpProductCreate(BaseModel):
    sku: str = Field(min_length=1, max_length=80)
    name: str = Field(min_length=1, max_length=200)
    category: str = "Retail"
    quantity: float = Field(ge=0)
    purchase_price_inr: float = Field(ge=0)
    selling_price_inr: float = Field(ge=0)
    reorder_threshold: float = Field(default=5.0, ge=0)
    supplier_name: Optional[str] = None


class ErpPartyCreate(BaseModel):
    party_type: str = Field(pattern="^(CUSTOMER|SUPPLIER)$")
    name: str = Field(min_length=1, max_length=200)
    contact_info: Optional[str] = None
    notes: Optional[str] = None


class ErpTxCreate(BaseModel):
    tx_type: str = Field(pattern="^(SALE|PURCHASE|EXPENSE|REVERSAL)$")
    product_id: Optional[int] = None
    party_id: Optional[int] = None
    quantity: float = Field(gt=0)
    unit_price_inr: float = Field(ge=0)
    tax_percent: float = Field(default=0.0, ge=0, le=50.0)
    notes: Optional[str] = None


class ErpEmployeeCreate(BaseModel):
    name: str = Field(min_length=1, max_length=180)
    role_title: str = Field(min_length=1, max_length=120)
    joining_date: str = "2026-01-15"
    monthly_salary_inr: float = Field(ge=0)
    attendance_days: int = Field(default=26, ge=0, le=31)
    leave_days: int = Field(default=0, ge=0, le=31)


class ErpAssetCreate(BaseModel):
    asset_name: str = Field(min_length=1, max_length=200)
    purchase_date: str = "2026-04-01"
    purchase_cost_inr: float = Field(gt=0)
    useful_life_years: int = Field(default=5, ge=1, le=50)
    residual_value_inr: float = Field(default=0.0, ge=0)
    depreciation_method: str = Field(default="SLM", pattern="^(SLM|WDV)$")


class TaskNoteCreate(BaseModel):
    item_type: str = Field(default="TASK", pattern="^(TASK|NOTE)$")
    title: str = Field(min_length=1, max_length=200)
    body: Optional[str] = None
    status: str = Field(default="TODO", pattern="^(TODO|IN_PROGRESS|DONE)$")
    priority: str = Field(default="MEDIUM", pattern="^(LOW|MEDIUM|HIGH)$")
    due_date: Optional[str] = None


@router.get("/erp/dashboard")
def erp_dashboard(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return get_erp_dashboard_summary(db, user)


@router.post("/erp/products", status_code=status.HTTP_201_CREATED)
def add_erp_product(payload: ErpProductCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rec = ErpProduct(user_id=user.id, **payload.model_dump())
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return {"id": rec.id, "sku": rec.sku, "quantity": rec.quantity}


@router.post("/erp/parties", status_code=status.HTTP_201_CREATED)
def add_erp_party(payload: ErpPartyCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rec = ErpParty(user_id=user.id, **payload.model_dump())
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return {"id": rec.id, "name": rec.name}


@router.post("/erp/transactions", status_code=status.HTTP_201_CREATED)
def create_erp_tx(payload: ErpTxCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        return record_erp_transaction(db, user, **payload.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/erp/employees", status_code=status.HTTP_201_CREATED)
def add_erp_employee(payload: ErpEmployeeCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rec = ErpEmployee(user_id=user.id, **payload.model_dump())
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return {"id": rec.id, "name": rec.name}


@router.post("/erp/assets", status_code=status.HTTP_201_CREATED)
def add_erp_asset(payload: ErpAssetCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rec = ErpAsset(user_id=user.id, **payload.model_dump())
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return {"id": rec.id, "asset_name": rec.asset_name}


@router.get("/erp/tasks-notes")
def list_tasks_notes(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(WorkspaceNoteTask).filter(WorkspaceNoteTask.user_id == user.id).order_by(WorkspaceNoteTask.updated_at.desc()).all()
    return [
        {"id": r.id, "item_type": r.item_type, "title": r.title, "body": r.body, "status": r.status, "priority": r.priority, "due_date": r.due_date}
        for r in rows
    ]


@router.post("/erp/tasks-notes", status_code=status.HTTP_201_CREATED)
def create_task_note(payload: TaskNoteCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rec = WorkspaceNoteTask(user_id=user.id, **payload.model_dump())
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return {"id": rec.id, "title": rec.title, "status": rec.status}


@router.patch("/erp/tasks-notes/{item_id}")
def update_task_status(item_id: int, status_value: str = Query(pattern="^(TODO|IN_PROGRESS|DONE)$"), user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rec = db.query(WorkspaceNoteTask).filter(WorkspaceNoteTask.id == item_id, WorkspaceNoteTask.user_id == user.id).first()
    if not rec:
        raise HTTPException(status_code=404, detail="Item not found")
    rec.status = status_value
    db.commit()
    return {"id": rec.id, "status": rec.status}


# --- OFFICE PRODUCTIVITY, GRAPHRAG, SAFE NL ANALYTICS & 100-CASE EVAL ---

class DocxExportRequest(BaseModel):
    title: str = "JanSeva Preparation Draft"
    body_text: str


class CsvSafeExportRequest(BaseModel):
    rows: List[List[Any]]


class QRInspectRequest(BaseModel):
    payload_text: str


class GraphRagRequest(BaseModel):
    query: str = Field(min_length=2, max_length=300)
    as_of_year: Optional[str] = None


class NlAnalyticsRequest(BaseModel):
    question: str = Field(min_length=2, max_length=300)


@router.get("/office/templates")
def get_preparation_templates():
    return PREPARATION_TEMPLATES


@router.post("/office/export-docx")
def download_docx(payload: DocxExportRequest, user: User = Depends(get_current_user)):
    raw = export_markdown_to_docx_bytes(payload.title, payload.body_text)
    return Response(
        content=raw,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": 'attachment; filename="janseva_draft.docx"'},
    )


@router.post("/office/export-csv")
def download_safe_csv(payload: CsvSafeExportRequest, user: User = Depends(get_current_user)):
    raw = export_safe_csv_bytes(payload.rows)
    return Response(
        content=raw,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="janseva_safe_sheet.csv"'},
    )


@router.post("/office/inspect-qr")
def inspect_qr(payload: QRInspectRequest):
    return inspect_qr_payload_safety(payload.payload_text)


@router.post("/ai/graph-rag")
def run_graph_rag(payload: GraphRagRequest, request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    enforce_rate_limit(request, "ai_graph_rag", settings.RATE_LIMIT_AI_PER_MIN, account_key=user.id)
    return graph_rag_and_temporal_search(db, payload.query, payload.as_of_year)


@router.post("/ai/nl-analytics")
def run_nl_data_analytics(payload: NlAnalyticsRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return run_safe_nl_analytics(db, user, payload.question)


@router.post("/admin/evaluations/run-100")
def trigger_eval_100(mode: str = "deterministic", admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    res = run_eval_100_suite(db, mode=mode)
    log_audit_event(db, "admin_run_evaluation_100", "evaluation_run", user_id=admin.id, resource_id=res["run_uuid"])
    return res


@router.get("/developer/diagnostics")
def developer_runtime_diagnostics(user: User = Depends(get_current_user)):
    return {
        "api_version": "4.0.0",
        "router_metrics": model_router.get_metrics(),
        "semantic_cache": semantic_cache.stats(),
        "integrations_status": {
            "digilocker": "BLOCKED_EXTERNAL_PERMISSION (official portal link provided)",
            "umang": "BLOCKED_EXTERNAL_PERMISSION (official portal link provided)",
            "api_setu": "BLOCKED_EXTERNAL_PERMISSION (requires institutional onboarding)",
            "bhashini": "BLOCKED_EXTERNAL_PERMISSION (local script UI + browser TTS active)",
            "data_gov_in": "CURATED_PORTAL_REFERENCE",
        },
    }
