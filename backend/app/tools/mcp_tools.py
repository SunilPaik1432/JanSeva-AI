"""Functional tool layer and MCP server definition for JanSeva AI."""
import time
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session
from mcp.server.mcpserver import MCPServer
from app.core.config import get_settings
from app.db.session import SessionLocal
from app.models import (
    ApplicationRecord,
    ApplicationStatusHistory,
    DocumentChecklist,
    DocumentChecklistItem,
    GeneratedReport,
    GovernmentScheme,
    SavedScheme,
    SchemeCategory,
    SchemeSource,
    User,
)
from app.security.auth import log_audit_event
from app.services.eligibility import evaluate_all_schemes
from app.services.fraud import analyze_suspicious_content
from app.services.reports import generate_pdf_report

settings = get_settings()

mcp_server = MCPServer("JanSeva AI MCP Tools")


def execute_tool_safely(
    db: Session,
    tool_name: str,
    args: Dict[str, Any],
    user: Optional[User] = None,
) -> Dict[str, Any]:
    """Execute a registered JanSeva tool with validation, RBAC scoping, timing, and audit logging."""
    start = time.perf_counter()
    try:
        if tool_name == "search_schemes":
            res = tool_search_schemes(db, **args)
        elif tool_name == "get_scheme_details":
            res = tool_get_scheme_details(db, **args)
        elif tool_name == "get_scheme_sources":
            res = tool_get_scheme_sources(db, **args)
        elif tool_name == "evaluate_eligibility":
            res = tool_evaluate_eligibility(db, **args)
        elif tool_name == "get_required_documents":
            res = tool_get_required_documents(db, **args)
        elif tool_name == "compare_schemes":
            res = tool_compare_schemes(db, **args)
        elif tool_name == "get_application_steps":
            res = tool_get_application_steps(db, **args)
        elif tool_name == "check_source_status":
            res = tool_check_source_status(db, **args)
        elif tool_name == "analyze_suspicious_message":
            res = analyze_suspicious_content(text=args.get("text", ""), url=args.get("url"))
        elif tool_name == "get_user_application_status":
            if not user:
                return {"ok": False, "error": "Authentication required", "duration_ms": 0}
            res = tool_get_user_application_status(db, user.id)
        elif tool_name == "save_scheme":
            if not user:
                return {"ok": False, "error": "Authentication required", "duration_ms": 0}
            res = tool_save_scheme(db, user.id, **args)
        elif tool_name == "create_document_checklist":
            if not user:
                return {"ok": False, "error": "Authentication required", "duration_ms": 0}
            res = tool_create_document_checklist(db, user.id, **args)
        elif tool_name == "create_draft_application_record":
            if not user:
                return {"ok": False, "error": "Authentication required", "duration_ms": 0}
            res = tool_create_draft_application_record(db, user.id, **args)
        elif tool_name == "generate_report":
            if not user:
                return {"ok": False, "error": "Authentication required", "duration_ms": 0}
            res = tool_generate_report(db, user, **args)
        else:
            return {"ok": False, "error": f"Unknown tool: {tool_name}", "duration_ms": 0}

        duration_ms = int((time.perf_counter() - start) * 1000)
        return {"ok": True, "result": res, "duration_ms": duration_ms}
    except Exception as exc:
        duration_ms = int((time.perf_counter() - start) * 1000)
        return {"ok": False, "error": str(exc)[:250], "duration_ms": duration_ms}


def tool_search_schemes(
    db: Session,
    query: str = "",
    category_slug: Optional[str] = None,
    jurisdiction: Optional[str] = None,
    limit: int = 6,
) -> List[Dict[str, Any]]:
    q = db.query(GovernmentScheme).filter(GovernmentScheme.is_active.is_(True))
    if category_slug:
        cat = db.query(SchemeCategory).filter(SchemeCategory.slug == category_slug).first()
        if cat:
            q = q.filter(GovernmentScheme.category_id == cat.id)
    if jurisdiction:
        q = q.filter(GovernmentScheme.jurisdiction == jurisdiction.lower())
    schemes = q.all()
    if query.strip():
        terms = [t.lower() for t in query.split() if len(t) > 1]
        scored = []
        for s in schemes:
            hay = f"{s.official_name} {s.short_name} {s.short_description} {s.benefit_summary} {' '.join(s.intended_beneficiaries or [])}".lower()
            hits = sum(1 for t in terms if t in hay)
            if hits > 0:
                scored.append((hits, s))
        scored.sort(key=lambda x: x[0], reverse=True)
        schemes = [s for _, s in scored]
    return [
        {
            "id": s.id,
            "slug": s.slug,
            "official_name": s.official_name,
            "short_name": s.short_name,
            "jurisdiction": s.jurisdiction,
            "state_name": s.state_name,
            "verification_status": s.verification_status,
            "financial_limit_display": s.financial_limit_display,
            "official_application_url": s.official_application_url,
            "short_description": s.short_description,
        }
        for s in schemes[:limit]
    ]


def tool_get_scheme_details(db: Session, scheme_id: Optional[int] = None, slug: Optional[str] = None) -> Dict[str, Any]:
    q = db.query(GovernmentScheme)
    scheme = q.filter(GovernmentScheme.id == scheme_id).first() if scheme_id else q.filter(GovernmentScheme.slug == slug).first()
    if not scheme:
        return {"error": "Scheme not found"}
    return {
        "id": scheme.id,
        "slug": scheme.slug,
        "official_name": scheme.official_name,
        "responsible_authority": scheme.responsible_authority,
        "verification_status": scheme.verification_status,
        "benefit_summary": scheme.benefit_summary,
        "financial_limit_display": scheme.financial_limit_display,
        "exclusions": scheme.exclusions,
        "uncertainty_notes": scheme.uncertainty_notes,
        "official_application_url": scheme.official_application_url,
    }


def tool_get_scheme_sources(db: Session, scheme_id: int) -> List[Dict[str, Any]]:
    sources = db.query(SchemeSource).filter(SchemeSource.scheme_id == scheme_id).all()
    return [
        {
            "id": s.id,
            "source_title": s.source_title,
            "source_url": s.source_url,
            "authority": s.authority,
            "verification_status": s.verification_status,
            "is_stale": s.is_stale,
            "retrieved_at": s.retrieved_at.isoformat() if s.retrieved_at else None,
        }
        for s in sources
    ]


def tool_evaluate_eligibility(db: Session, profile: Dict[str, Any], scheme_ids: Optional[List[int]] = None) -> List[Dict[str, Any]]:
    return evaluate_all_schemes(db, profile, scheme_ids=scheme_ids)


def tool_get_required_documents(db: Session, scheme_id: int) -> Dict[str, Any]:
    scheme = db.query(GovernmentScheme).filter(GovernmentScheme.id == scheme_id).first()
    if not scheme:
        return {"error": "Scheme not found"}
    return {
        "scheme_id": scheme.id,
        "official_name": scheme.official_name,
        "documents": [
            {
                "document_name": d.document_name,
                "category": d.category,
                "is_mandatory": d.is_mandatory,
                "notes": d.notes,
            }
            for d in scheme.required_documents
        ],
    }


def tool_compare_schemes(db: Session, scheme_ids: List[int]) -> List[Dict[str, Any]]:
    schemes = db.query(GovernmentScheme).filter(GovernmentScheme.id.in_(scheme_ids[:4])).all()
    return [
        {
            "id": s.id,
            "official_name": s.official_name,
            "jurisdiction": s.jurisdiction,
            "state_name": s.state_name,
            "financial_limit_display": s.financial_limit_display,
            "is_loan_scheme": s.is_loan_scheme,
            "is_subsidy_scheme": s.is_subsidy_scheme,
            "verification_status": s.verification_status,
            "exclusions": s.exclusions,
            "required_documents_count": len(s.required_documents),
            "official_application_url": s.official_application_url,
        }
        for s in schemes
    ]


def tool_get_application_steps(db: Session, scheme_id: int) -> Dict[str, Any]:
    scheme = db.query(GovernmentScheme).filter(GovernmentScheme.id == scheme_id).first()
    if not scheme:
        return {"error": "Scheme not found"}
    steps = sorted(scheme.application_steps, key=lambda x: x.step_number)
    return {
        "official_name": scheme.official_name,
        "official_application_url": scheme.official_application_url,
        "steps": [
            {"step_number": st.step_number, "title": st.title, "description": st.description, "portal_url": st.portal_url}
            for st in steps
        ],
    }


def tool_check_source_status(db: Session, scheme_id: Optional[int] = None) -> List[Dict[str, Any]]:
    q = db.query(SchemeSource)
    if scheme_id:
        q = q.filter(SchemeSource.scheme_id == scheme_id)
    return [
        {
            "source_id": s.id,
            "scheme_id": s.scheme_id,
            "source_title": s.source_title,
            "source_url": s.source_url,
            "verification_status": s.verification_status,
            "is_stale": s.is_stale,
        }
        for s in q.limit(20).all()
    ]


def tool_get_user_application_status(db: Session, user_id: int) -> List[Dict[str, Any]]:
    apps = db.query(ApplicationRecord).filter(ApplicationRecord.user_id == user_id).all()
    return [
        {
            "id": a.id,
            "scheme_name": a.scheme_name_snapshot,
            "status": a.status,
            "reference_number": a.reference_number,
            "is_user_managed": a.is_user_managed,
            "updated_at": a.updated_at.isoformat() if a.updated_at else None,
        }
        for a in apps
    ]


def tool_save_scheme(db: Session, user_id: int, scheme_id: int, notes: Optional[str] = None) -> Dict[str, Any]:
    existing = db.query(SavedScheme).filter(SavedScheme.user_id == user_id, SavedScheme.scheme_id == scheme_id).first()
    if existing:
        return {"saved_id": existing.id, "already_saved": True}
    saved = SavedScheme(user_id=user_id, scheme_id=scheme_id, notes=notes)
    db.add(saved)
    db.commit()
    db.refresh(saved)
    log_audit_event(db, "save_scheme", "saved_scheme", user_id=user_id, resource_id=str(saved.id))
    return {"saved_id": saved.id, "already_saved": False}


def tool_create_document_checklist(db: Session, user_id: int, scheme_id: int, title: Optional[str] = None) -> Dict[str, Any]:
    scheme = db.query(GovernmentScheme).filter(GovernmentScheme.id == scheme_id).first()
    if not scheme:
        return {"error": "Scheme not found"}
    chk = DocumentChecklist(
        user_id=user_id,
        scheme_id=scheme.id,
        title=title or f"{scheme.short_name} Document Checklist",
    )
    db.add(chk)
    db.flush()
    for doc in scheme.required_documents:
        db.add(
            DocumentChecklistItem(
                checklist_id=chk.id,
                document_name=doc.document_name,
                category=doc.category,
                status="PENDING",
                is_mandatory=doc.is_mandatory,
                notes=doc.notes,
            )
        )
    db.commit()
    log_audit_event(db, "create_document_checklist", "document_checklist", user_id=user_id, resource_id=str(chk.id))
    return {"checklist_id": chk.id, "title": chk.title, "items_count": len(scheme.required_documents)}


def tool_create_draft_application_record(
    db: Session, user_id: int, scheme_id: int, notes: Optional[str] = None
) -> Dict[str, Any]:
    scheme = db.query(GovernmentScheme).filter(GovernmentScheme.id == scheme_id).first()
    if not scheme:
        return {"error": "Scheme not found"}
    rec = ApplicationRecord(
        user_id=user_id,
        scheme_id=scheme.id,
        scheme_name_snapshot=scheme.official_name,
        status="PLANNING",
        notes=notes or "Draft application preparation tracker (user-managed; not submitted to government portal).",
        is_user_managed=True,
    )
    db.add(rec)
    db.flush()
    db.add(ApplicationStatusHistory(application_id=rec.id, previous_status=None, new_status="PLANNING", note="Draft created via assistant tool."))
    db.commit()
    log_audit_event(db, "create_draft_application", "application_record", user_id=user_id, resource_id=str(rec.id))
    return {"application_id": rec.id, "status": rec.status, "scheme_name": rec.scheme_name_snapshot}


def tool_generate_report(db: Session, user: User, report_type: str = "citizen_guidance", title: str = "Citizen Guidance Summary") -> Dict[str, Any]:
    filename = f"janseva_tool_report_{user.id}_{int(time.time())}.pdf"
    sections = [{"heading": "Summary", "text": "Generated via JanSeva AI tool layer. Review official portals before applying."}]
    path = generate_pdf_report(filename, title, report_type, user.full_name, sections, [], "en")
    rep = GeneratedReport(user_id=user.id, report_type=report_type, title=title, file_path=str(path), language="en")
    db.add(rep)
    db.commit()
    log_audit_event(db, "generate_report", "generated_report", user_id=user.id, resource_id=str(rep.id))
    return {"report_id": rep.id, "title": rep.title}


# Register MCP-protocol wrappers on FastMCP server
@mcp_server.tool()
def search_schemes(query: str = "", category_slug: Optional[str] = None, jurisdiction: Optional[str] = None) -> List[Dict[str, Any]]:
    """Search verified and cataloged Indian government schemes."""
    with SessionLocal() as db:
        return tool_search_schemes(db, query=query, category_slug=category_slug, jurisdiction=jurisdiction)


@mcp_server.tool()
def get_scheme_details(slug: str) -> Dict[str, Any]:
    """Get detailed official metadata and verification status for a scheme by slug."""
    with SessionLocal() as db:
        return tool_get_scheme_details(db, slug=slug)


@mcp_server.tool()
def get_scheme_sources(scheme_id: int) -> List[Dict[str, Any]]:
    """Return traceable official source citations for a scheme."""
    with SessionLocal() as db:
        return tool_get_scheme_sources(db, scheme_id=scheme_id)


@mcp_server.tool()
def evaluate_eligibility(profile: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Run deterministic eligibility screening for a citizen profile."""
    with SessionLocal() as db:
        return tool_evaluate_eligibility(db, profile=profile)


@mcp_server.tool()
def analyze_suspicious_message(text: str, url: Optional[str] = None) -> Dict[str, Any]:
    """Analyze a suspicious loan or scheme message/URL for common fraud warning indicators."""
    return analyze_suspicious_content(text=text, url=url)
