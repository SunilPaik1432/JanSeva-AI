import json
import time
from pathlib import Path
from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy.orm import Session
from app.agents.orchestrator import run_janseva_orchestrator, stream_janseva_orchestrator
from app.core.config import get_settings
from app.security.rate_limit import enforce_rate_limit
from app.db.session import get_db
from app.models import (
    ApplicationRecord,
    ApplicationStatusHistory,
    ChatMessage,
    ChatSession,
    DocumentChecklist,
    DocumentChecklistItem,
    DocumentExtraction,
    EligibilityAssessment,
    GeneratedReport,
    GovernmentScheme,
    Notification,
    SavedScheme,
    UploadedDocument,
    User,
)
from app.schemas.all import (
    ApplicationCreateRequest,
    ApplicationUpdateRequest,
    ChatMessageRequest,
    ChatSessionCreate,
    ChatSessionRename,
    ChecklistCreateRequest,
    ChecklistItemUpdate,
    FraudAnalyzeRequest,
    ReportGenerateRequest,
    SaveSchemeRequest,
)
from app.security.auth import get_current_user, log_audit_event
from app.services.document_intel import extract_document_safely, validate_and_store_upload
from app.services.fraud import analyze_suspicious_content
from app.services.ollama_client import check_ollama_health, generate_chat_completion
from app.services.reports import generate_pdf_report

router = APIRouter(tags=["citizen-workflows"])


@router.get("/api/dashboard")
def get_dashboard(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    saved = db.query(SavedScheme).filter(SavedScheme.user_id == user.id).order_by(SavedScheme.created_at.desc()).all()
    assessments = (
        db.query(EligibilityAssessment)
        .filter(EligibilityAssessment.user_id == user.id)
        .order_by(EligibilityAssessment.created_at.desc())
        .limit(5)
        .all()
    )
    checklists = (
        db.query(DocumentChecklist)
        .filter(DocumentChecklist.user_id == user.id)
        .order_by(DocumentChecklist.updated_at.desc())
        .all()
    )
    applications = (
        db.query(ApplicationRecord)
        .filter(ApplicationRecord.user_id == user.id)
        .order_by(ApplicationRecord.updated_at.desc())
        .all()
    )
    sessions = (
        db.query(ChatSession)
        .filter(ChatSession.user_id == user.id)
        .order_by(ChatSession.updated_at.desc())
        .limit(5)
        .all()
    )
    notifications = (
        db.query(Notification)
        .filter(Notification.user_id == user.id)
        .order_by(Notification.created_at.desc())
        .limit(10)
        .all()
    )

    total_items = sum(len(c.items) for c in checklists)
    completed_items = sum(sum(1 for it in c.items if it.status in ("AVAILABLE", "NOT_APPLICABLE")) for c in checklists)

    # Profile-based recommended verified schemes
    all_verified = (
        db.query(GovernmentScheme)
        .filter(GovernmentScheme.is_active.is_(True), GovernmentScheme.verification_status == "VERIFIED")
        .all()
    )
    recs = []
    p = user.profile
    for s in all_verified:
        score = 0
        if p:
            if p.is_student and s.category and s.category.slug == "education-scholarships":
                score += 3
            if p.is_farmer and s.category and s.category.slug == "agriculture-farmers":
                score += 3
            if p.owns_business and s.category and s.category.slug == "business-entrepreneurship":
                score += 3
            if p.state and s.state_name and p.state.lower() == s.state_name.lower():
                score += 2
        recs.append((score, s))
    recs.sort(key=lambda x: x[0], reverse=True)

    return {
        "metrics": {
            "saved_schemes_count": len(saved),
            "assessments_count": db.query(EligibilityAssessment).filter(EligibilityAssessment.user_id == user.id).count(),
            "checklist_items_completed": completed_items,
            "checklist_items_total": total_items,
            "tracked_applications_count": len(applications),
            "unread_notifications_count": sum(1 for n in notifications if not n.is_read),
        },
        "saved_schemes": [
            {
                "id": sv.id,
                "scheme_id": sv.scheme_id,
                "slug": sv.scheme.slug if sv.scheme else None,
                "short_name": sv.scheme.short_name if sv.scheme else "",
                "verification_status": sv.scheme.verification_status if sv.scheme else "UNVERIFIED",
                "notes": sv.notes,
            }
            for sv in saved[:6]
        ],
        "recent_assessments": [
            {
                "id": a.id,
                "title": a.title,
                "likely_eligible_count": a.likely_eligible_count,
                "potentially_eligible_count": a.potentially_eligible_count,
                "created_at": a.created_at.isoformat(),
            }
            for a in assessments
        ],
        "tracked_applications": [
            {
                "id": app.id,
                "scheme_name": app.scheme_name_snapshot,
                "status": app.status,
                "reference_number": app.reference_number,
                "is_user_managed": app.is_user_managed,
                "updated_at": app.updated_at.isoformat(),
            }
            for app in applications[:5]
        ],
        "recent_chats": [
            {
                "id": cs.id,
                "title": cs.title,
                "language": cs.language,
                "is_demo_example": cs.is_demo_example,
                "updated_at": cs.updated_at.isoformat(),
            }
            for cs in sessions
        ],
        "recommended_schemes": [
            {
                "id": s.id,
                "slug": s.slug,
                "short_name": s.short_name,
                "short_description": s.short_description,
                "jurisdiction": s.jurisdiction,
                "verification_status": s.verification_status,
            }
            for _, s in recs[:4]
        ],
        "notifications": [
            {
                "id": n.id,
                "title": n.title,
                "message": n.message,
                "category": n.category,
                "related_url": n.related_url,
                "is_read": n.is_read,
                "created_at": n.created_at.isoformat(),
            }
            for n in notifications
        ],
    }


@router.get("/api/saved-schemes")
def list_saved_schemes(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(SavedScheme).filter(SavedScheme.user_id == user.id).order_by(SavedScheme.created_at.desc()).all()
    return [
        {
            "id": sv.id,
            "scheme_id": sv.scheme_id,
            "slug": sv.scheme.slug if sv.scheme else None,
            "official_name": sv.scheme.official_name if sv.scheme else "",
            "short_name": sv.scheme.short_name if sv.scheme else "",
            "verification_status": sv.scheme.verification_status if sv.scheme else "UNVERIFIED",
            "notes": sv.notes,
            "created_at": sv.created_at.isoformat(),
        }
        for sv in rows
    ]


@router.post("/api/saved-schemes", status_code=status.HTTP_201_CREATED)
def save_scheme(payload: SaveSchemeRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    scheme = db.query(GovernmentScheme).filter(GovernmentScheme.id == payload.scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scheme not found")
    existing = db.query(SavedScheme).filter(SavedScheme.user_id == user.id, SavedScheme.scheme_id == payload.scheme_id).first()
    if existing:
        return {"id": existing.id, "scheme_id": existing.scheme_id, "already_saved": True}
    sv = SavedScheme(user_id=user.id, scheme_id=payload.scheme_id, notes=payload.notes)
    db.add(sv)
    db.commit()
    db.refresh(sv)
    return {"id": sv.id, "scheme_id": sv.scheme_id, "already_saved": False}


@router.delete("/api/saved-schemes/{scheme_id}")
def unsave_scheme(scheme_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    sv = db.query(SavedScheme).filter(SavedScheme.user_id == user.id, SavedScheme.scheme_id == scheme_id).first()
    if not sv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Saved scheme not found")
    db.delete(sv)
    db.commit()
    return {"status": "removed"}


# --- CHAT WORKSPACE ---

@router.get("/api/chat/sessions")
def list_chat_sessions(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    sessions = (
        db.query(ChatSession)
        .filter(ChatSession.user_id == user.id)
        .order_by(ChatSession.updated_at.desc())
        .all()
    )
    return {
        "model_health": check_ollama_health(),
        "sessions": [
            {
                "id": cs.id,
                "title": cs.title,
                "language": cs.language,
                "is_demo_example": cs.is_demo_example,
                "message_count": len(cs.messages),
                "updated_at": cs.updated_at.isoformat(),
            }
            for cs in sessions
        ],
    }


@router.post("/api/chat/sessions", status_code=status.HTTP_201_CREATED)
def create_chat_session(payload: ChatSessionCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    cs = ChatSession(user_id=user.id, title=(payload.title or "New Consultation").strip(), language=payload.language)
    db.add(cs)
    db.commit()
    db.refresh(cs)
    return {"id": cs.id, "title": cs.title, "language": cs.language, "messages": []}


@router.get("/api/chat/sessions/{session_id}")
def get_chat_session(session_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    cs = db.query(ChatSession).filter(ChatSession.id == session_id, ChatSession.user_id == user.id).first()
    if not cs:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat session not found")
    return {
        "id": cs.id,
        "title": cs.title,
        "language": cs.language,
        "is_demo_example": cs.is_demo_example,
        "messages": [
            {
                "id": m.id,
                "role": m.role,
                "content": m.content,
                "language": m.language,
                "citations": m.citations,
                "tool_events": m.tool_events,
                "model_used": m.model_used,
                "fallback_used": m.fallback_used,
                "latency_ms": m.latency_ms,
                "created_at": m.created_at.isoformat(),
            }
            for m in sorted(cs.messages, key=lambda x: x.id)
        ],
    }


@router.patch("/api/chat/sessions/{session_id}")
def rename_chat_session(
    session_id: int,
    payload: ChatSessionRename,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cs = db.query(ChatSession).filter(ChatSession.id == session_id, ChatSession.user_id == user.id).first()
    if not cs:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat session not found")
    cs.title = payload.title.strip()
    db.commit()
    return {"id": cs.id, "title": cs.title}


@router.delete("/api/chat/sessions/{session_id}")
def delete_chat_session(session_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    cs = db.query(ChatSession).filter(ChatSession.id == session_id, ChatSession.user_id == user.id).first()
    if not cs:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat session not found")
    db.delete(cs)
    db.commit()
    return {"status": "deleted"}


@router.delete("/api/chat/sessions")
def clear_all_chat_history(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    sessions = db.query(ChatSession).filter(ChatSession.user_id == user.id).all()
    count = len(sessions)
    for s in sessions:
        db.delete(s)
    db.commit()
    log_audit_event(db, "clear_chat_history", "chat_session", user_id=user.id, details={"deleted_count": count})
    return {"status": "cleared", "deleted_count": count}


def _handle_chat_turn(payload: ChatMessageRequest, user: User, db: Session) -> Dict[str, Any]:
    if payload.session_id:
        cs = db.query(ChatSession).filter(ChatSession.id == payload.session_id, ChatSession.user_id == user.id).first()
        if not cs:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat session not found")
    else:
        cs = ChatSession(
            user_id=user.id,
            title="New Consultation",
            language=payload.language,
        )
        db.add(cs)
        db.flush()

    recent_history = [
        {"role": m.role, "content": m.content}
        for m in sorted(cs.messages, key=lambda x: x.id)[-4:]
    ]

    save_history = user.preferences.save_chat_history if user.preferences else True
    user_msg = None
    if save_history:
        user_msg = ChatMessage(
            session_id=cs.id,
            role="user",
            content=payload.message.strip(),
            language=payload.language,
        )
        db.add(user_msg)
        db.flush()

    result = run_janseva_orchestrator(
        db=db,
        user=user,
        query=payload.message,
        language=payload.language,
        session_id=cs.id,
        recent_history=recent_history,
        include_profile_context=payload.include_profile_context,
        page_context=payload.page_context,
        allow_hosted=payload.allow_hosted,
    )

    assistant_msg_id = None
    if save_history:
        asst = ChatMessage(
            session_id=cs.id,
            role="assistant",
            content=result["answer"],
            language=payload.language,
            citations=result["citations"],
            tool_events=result["tool_events"],
            model_used=result["model_used"],
            fallback_used=result["fallback_used"],
            latency_ms=result["total_duration_ms"],
        )
        db.add(asst)
        if cs.title == "New Consultation":
            cs.title = payload.message.strip()[:55]
        db.commit()
        db.refresh(asst)
        assistant_msg_id = asst.id
    else:
        db.commit()

    return {
        "session_id": cs.id,
        "message_id": assistant_msg_id,
        "workflow": result["workflow"],
        "answer": result["answer"],
        "citations": result["citations"],
        "tool_events": result["tool_events"],
        "model_used": result["model_used"],
        "fallback_used": result["fallback_used"],
        "latency_ms": result["total_duration_ms"],
        "run_uuid": result["run_uuid"],
    }


@router.post("/api/chat/messages")
def send_chat_message(
    payload: ChatMessageRequest,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    enforce_rate_limit(request, "ai_chat", get_settings().RATE_LIMIT_AI_PER_MIN, account_key=user.id)
    return _handle_chat_turn(payload, user, db)


@router.post("/api/chat/stream")
def stream_chat_message(
    payload: ChatMessageRequest,
    request: Request,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """True token-by-token Server-Sent Events endpoint from local Ollama with fallback."""
    enforce_rate_limit(request, "ai_chat", get_settings().RATE_LIMIT_AI_PER_MIN, account_key=user.id)
    if payload.session_id:
        cs = db.query(ChatSession).filter(ChatSession.id == payload.session_id, ChatSession.user_id == user.id).first()
        if not cs:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat session not found")
    else:
        cs = ChatSession(
            user_id=user.id,
            title="New Consultation",
            language=payload.language,
        )
        db.add(cs)
        db.flush()

    recent_history = [
        {"role": m.role, "content": m.content}
        for m in sorted(cs.messages, key=lambda x: x.id)[-3:]
    ]
    save_history = user.preferences.save_chat_history if user.preferences else True
    if save_history:
        db.add(ChatMessage(session_id=cs.id, role="user", content=payload.message.strip(), language=payload.language))
        db.commit()
    else:
        db.commit()

    def event_stream():
        final_meta: Dict[str, Any] = {}
        for item in stream_janseva_orchestrator(
            db=db,
            user=user,
            query=payload.message,
            language=payload.language,
            session_id=cs.id,
            recent_history=recent_history,
            include_profile_context=payload.include_profile_context,
            page_context=payload.page_context,
            allow_hosted=payload.allow_hosted,
        ):
            ev = item["event"]
            data = dict(item["data"])
            if ev == "metadata":
                data["session_id"] = cs.id
            if ev == "final":
                final_meta = data
                msg_id = None
                if save_history:
                    asst = ChatMessage(
                        session_id=cs.id,
                        role="assistant",
                        content=data["answer"],
                        language=payload.language,
                        citations=data["citations"],
                        tool_events=data["tool_events"],
                        model_used=data["model_used"],
                        fallback_used=data["fallback_used"],
                        latency_ms=data["latency_ms"],
                    )
                    db.add(asst)
                    if cs.title == "New Consultation":
                        cs.title = payload.message.strip()[:55]
                    db.commit()
                    db.refresh(asst)
                    msg_id = asst.id
                yield f"event: done\ndata: {json.dumps({'session_id': cs.id, 'message_id': msg_id, **data})}\n\n"
            else:
                yield f"event: {ev}\ndata: {json.dumps(data)}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


# --- DOCUMENT CHECKLISTS & UPLOADED DOCUMENTS ---

@router.get("/api/checklists")
def list_checklists(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(DocumentChecklist).filter(DocumentChecklist.user_id == user.id).order_by(DocumentChecklist.updated_at.desc()).all()
    out = []
    for chk in rows:
        total = len(chk.items)
        done = sum(1 for i in chk.items if i.status in ("AVAILABLE", "NOT_APPLICABLE"))
        out.append({
            "id": chk.id,
            "scheme_id": chk.scheme_id,
            "scheme_name": chk.scheme.short_name if chk.scheme else None,
            "title": chk.title,
            "progress_percent": int((done / total) * 100) if total else 0,
            "completed_count": done,
            "total_count": total,
            "items": [
                {
                    "id": it.id,
                    "document_name": it.document_name,
                    "category": it.category,
                    "status": it.status,
                    "is_mandatory": it.is_mandatory,
                    "notes": it.notes,
                }
                for it in chk.items
            ],
            "updated_at": chk.updated_at.isoformat(),
        })
    return out


@router.post("/api/checklists", status_code=status.HTTP_201_CREATED)
def create_checklist(payload: ChecklistCreateRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    scheme = None
    if payload.scheme_id:
        scheme = db.query(GovernmentScheme).filter(GovernmentScheme.id == payload.scheme_id).first()
        if not scheme:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scheme not found")

    title = payload.title or (f"{scheme.short_name} Document Checklist" if scheme else "Custom Document Checklist")
    chk = DocumentChecklist(user_id=user.id, scheme_id=scheme.id if scheme else None, title=title)
    db.add(chk)
    db.flush()

    if scheme:
        for d in scheme.required_documents:
            db.add(
                DocumentChecklistItem(
                    checklist_id=chk.id,
                    document_name=d.document_name,
                    category=d.category,
                    status="PENDING",
                    is_mandatory=d.is_mandatory,
                    notes=d.notes,
                )
            )
    if payload.custom_items:
        for item in payload.custom_items:
            db.add(
                DocumentChecklistItem(
                    checklist_id=chk.id,
                    document_name=str(item.get("document_name", "Custom Document"))[:200],
                    category=str(item.get("category", "other"))[:60],
                    status="PENDING",
                    is_mandatory=bool(item.get("is_mandatory", True)),
                    notes=item.get("notes"),
                )
            )
    db.commit()
    db.refresh(chk)
    return {"id": chk.id, "title": chk.title}


@router.patch("/api/checklists/{checklist_id}/items/{item_id}")
def update_checklist_item(
    checklist_id: int,
    item_id: int,
    payload: ChecklistItemUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    chk = db.query(DocumentChecklist).filter(DocumentChecklist.id == checklist_id, DocumentChecklist.user_id == user.id).first()
    if not chk:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Checklist not found")
    item = db.query(DocumentChecklistItem).filter(DocumentChecklistItem.id == item_id, DocumentChecklistItem.checklist_id == chk.id).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Checklist item not found")
    item.status = payload.status
    if payload.notes is not None:
        item.notes = payload.notes
    db.commit()
    return {"id": item.id, "status": item.status, "notes": item.notes}


@router.delete("/api/checklists/{checklist_id}")
def delete_checklist(checklist_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    chk = db.query(DocumentChecklist).filter(DocumentChecklist.id == checklist_id, DocumentChecklist.user_id == user.id).first()
    if not chk:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Checklist not found")
    db.delete(chk)
    db.commit()
    return {"status": "deleted"}


@router.get("/api/documents")
def list_uploaded_documents(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    docs = db.query(UploadedDocument).filter(UploadedDocument.user_id == user.id).order_by(UploadedDocument.uploaded_at.desc()).all()
    return [
        {
            "id": d.id,
            "original_filename": d.original_filename,
            "mime_type": d.mime_type,
            "file_size_bytes": d.file_size_bytes,
            "document_category": d.document_category,
            "is_synthetic_sample": d.is_synthetic_sample,
            "uploaded_at": d.uploaded_at.isoformat(),
            "extraction": {
                "method": d.extraction.extraction_method,
                "extracted_text_redacted": d.extraction.extracted_text_redacted,
                "detected_fields": d.extraction.detected_fields,
                "ocr_available": d.extraction.ocr_available,
                "user_confirmed": d.extraction.user_confirmed,
                "notes": d.extraction.notes,
            } if d.extraction else None,
        }
        for d in docs
    ]


@router.post("/api/documents/upload", status_code=status.HTTP_201_CREATED)
def upload_document(
    request: Request,
    file: UploadFile = File(...),
    document_category: str = Form(default="other"),
    is_synthetic_sample: bool = Form(default=True),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    enforce_rate_limit(request, "doc_upload", get_settings().RATE_LIMIT_TOOLS_PER_MIN, account_key=user.id)
    dest_path, safe_orig, size_bytes, mime = validate_and_store_upload(file, user.id)
    doc = UploadedDocument(
        user_id=user.id,
        original_filename=safe_orig,
        stored_filename=str(dest_path),
        mime_type=mime,
        file_size_bytes=size_bytes,
        document_category=document_category[:60],
        is_synthetic_sample=is_synthetic_sample,
    )
    db.add(doc)
    db.flush()

    ext = extract_document_safely(dest_path, mime)
    db.add(
        DocumentExtraction(
            document_id=doc.id,
            extraction_method=ext["method"],
            extracted_text_redacted=ext["extracted_text_redacted"],
            detected_fields=ext["detected_fields"],
            redaction_applied=True,
            ocr_available=ext["ocr_available"],
            user_confirmed=False,
            notes=ext["notes"],
        )
    )
    db.commit()
    log_audit_event(db, "upload_document", "uploaded_document", user_id=user.id, resource_id=str(doc.id))
    return {"id": doc.id, "original_filename": safe_orig, "extraction": ext}


@router.post("/api/documents/{doc_id}/confirm")
def confirm_document_extraction(doc_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    doc = db.query(UploadedDocument).filter(UploadedDocument.id == doc_id, UploadedDocument.user_id == user.id).first()
    if not doc or not doc.extraction:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    doc.extraction.user_confirmed = True
    db.commit()
    return {"id": doc.id, "user_confirmed": True}


@router.delete("/api/documents/{doc_id}")
def delete_document(doc_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    doc = db.query(UploadedDocument).filter(UploadedDocument.id == doc_id, UploadedDocument.user_id == user.id).first()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    try:
        p = Path(doc.stored_filename)
        if p.exists():
            p.unlink()
    except OSError as exc:
        raise HTTPException(500, "Unable to remove stored file") from exc
    db.delete(doc)
    db.commit()
    log_audit_event(db, "delete_document", "uploaded_document", user_id=user.id, resource_id=str(doc_id))
    return {"status": "deleted"}


# --- APPLICATION TRACKER ---

@router.get("/api/applications")
def list_applications(
    status_filter: Optional[str] = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(ApplicationRecord).filter(ApplicationRecord.user_id == user.id)
    if status_filter:
        q = q.filter(ApplicationRecord.status == status_filter)
    rows = q.order_by(ApplicationRecord.updated_at.desc()).all()
    return [
        {
            "id": a.id,
            "scheme_id": a.scheme_id,
            "checklist_id": a.checklist_id,
            "scheme_name": a.scheme_name_snapshot,
            "reference_number": a.reference_number,
            "status": a.status,
            "target_date": a.target_date,
            "notes": a.notes,
            "is_user_managed": a.is_user_managed,
            "created_at": a.created_at.isoformat(),
            "updated_at": a.updated_at.isoformat(),
            "history": [
                {
                    "id": h.id,
                    "previous_status": h.previous_status,
                    "new_status": h.new_status,
                    "note": h.note,
                    "changed_at": h.changed_at.isoformat(),
                }
                for h in sorted(a.history, key=lambda x: x.changed_at, reverse=True)
            ],
        }
        for a in rows
    ]


@router.post("/api/applications", status_code=status.HTTP_201_CREATED)
def create_application(payload: ApplicationCreateRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    scheme_name = payload.scheme_name
    if payload.scheme_id:
        scheme = db.query(GovernmentScheme).filter(GovernmentScheme.id == payload.scheme_id).first()
        if not scheme:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scheme not found")
        scheme_name = scheme.official_name
    if not scheme_name:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Provide scheme_id or scheme_name")

    rec = ApplicationRecord(
        user_id=user.id,
        scheme_id=payload.scheme_id,
        checklist_id=payload.checklist_id,
        scheme_name_snapshot=scheme_name,
        reference_number=payload.reference_number,
        status=payload.status,
        target_date=payload.target_date,
        notes=payload.notes,
        is_user_managed=True,
    )
    db.add(rec)
    db.flush()
    db.add(
        ApplicationStatusHistory(
            application_id=rec.id,
            previous_status=None,
            new_status=payload.status,
            note="Application tracker created (user-managed record).",
        )
    )
    db.add(
        Notification(
            user_id=user.id,
            title="Application tracker created",
            message=f"Tracking {scheme_name} with status {payload.status}.",
            category="application",
            related_url="/applications",
        )
    )
    db.commit()
    db.refresh(rec)
    return {"id": rec.id, "status": rec.status, "scheme_name": rec.scheme_name_snapshot}


@router.patch("/api/applications/{app_id}")
def update_application(
    app_id: int,
    payload: ApplicationUpdateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rec = db.query(ApplicationRecord).filter(ApplicationRecord.id == app_id, ApplicationRecord.user_id == user.id).first()
    if not rec:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application record not found")

    prev_status = rec.status
    if payload.status and payload.status != prev_status:
        rec.status = payload.status
        db.add(
            ApplicationStatusHistory(
                application_id=rec.id,
                previous_status=prev_status,
                new_status=payload.status,
                note=payload.history_note or f"Status updated from {prev_status} to {payload.status}.",
            )
        )
        db.add(
            Notification(
                user_id=user.id,
                title="Application status updated",
                message=f"{rec.scheme_name_snapshot} moved to {payload.status}.",
                category="application",
                related_url="/applications",
            )
        )

    if payload.reference_number is not None:
        rec.reference_number = payload.reference_number
    if payload.target_date is not None:
        rec.target_date = payload.target_date
    if payload.notes is not None:
        rec.notes = payload.notes

    db.commit()
    return {"id": rec.id, "status": rec.status}


@router.get("/api/applications/{app_id}/history")
def get_application_history(app_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rec = db.query(ApplicationRecord).filter(ApplicationRecord.id == app_id, ApplicationRecord.user_id == user.id).first()
    if not rec:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application record not found")
    return [
        {
            "id": h.id,
            "previous_status": h.previous_status,
            "new_status": h.new_status,
            "note": h.note,
            "changed_at": h.changed_at.isoformat(),
        }
        for h in sorted(rec.history, key=lambda x: x.changed_at, reverse=True)
    ]


@router.delete("/api/applications/{app_id}")
def delete_application(app_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rec = db.query(ApplicationRecord).filter(ApplicationRecord.id == app_id, ApplicationRecord.user_id == user.id).first()
    if not rec:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application record not found")
    db.delete(rec)
    db.commit()
    return {"status": "deleted"}


# --- FRAUD AWARENESS ---

@router.post("/api/fraud/analyze")
def analyze_fraud(payload: FraudAnalyzeRequest):
    result = analyze_suspicious_content(payload.text, payload.url)
    ai_note = None
    if payload.use_ai_explanation:
        llm = generate_chat_completion(
            "Explain briefly and calmly why citizens should verify the provided warning indicators on .gov.in portals. Never visit links or guarantee fraud/legitimacy.",
            f"Classification: {result['classification']}\nIndicators: {result['indicators']}",
            max_tokens=200,
        )
        if llm.get("ok"):
            ai_note = llm["text"]
    result["ai_explanation"] = ai_note
    return result


# --- REPORTS ---

@router.get("/api/reports")
def list_reports(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(GeneratedReport).filter(GeneratedReport.user_id == user.id).order_by(GeneratedReport.created_at.desc()).all()
    return [
        {
            "id": r.id,
            "report_type": r.report_type,
            "title": r.title,
            "language": r.language,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]


@router.post("/api/reports", status_code=status.HTTP_201_CREATED)
def create_report(payload: ReportGenerateRequest, request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    enforce_rate_limit(request, "report_generate", get_settings().RATE_LIMIT_TOOLS_PER_MIN, account_key=user.id)
    sections = []
    sources = []

    if payload.assessment_id:
        ass = db.query(EligibilityAssessment).filter(
            EligibilityAssessment.id == payload.assessment_id, EligibilityAssessment.user_id == user.id
        ).first()
        if ass:
            rows = [["Scheme", "Status", "Verification", "Match Ratio"]]
            for item in (ass.results_summary or [])[:12]:
                rows.append([
                    item.get("short_name", ""),
                    item.get("status", ""),
                    item.get("verification_status", ""),
                    str(item.get("known_rule_match_ratio", "")),
                ])
                for s in item.get("source_references", []):
                    sources.append({"title": s.get("title", ""), "url": s.get("url", ""), "status": s.get("verification_status", "")})
            sections.append({"heading": f"Eligibility Screening: {ass.title}", "rows": rows})

    if payload.scheme_ids:
        schemes = db.query(GovernmentScheme).filter(GovernmentScheme.id.in_(payload.scheme_ids)).all()
        rows = [["Scheme", "Jurisdiction", "Financial Limit", "Verification"]]
        for s in schemes:
            rows.append([s.short_name, s.jurisdiction, s.financial_limit_display or "See portal", s.verification_status])
            if s.official_application_url:
                sources.append({"title": s.short_name, "url": s.official_application_url, "status": s.verification_status})
        sections.append({"heading": "Scheme Comparison", "rows": rows})

    if payload.checklist_id:
        chk = db.query(DocumentChecklist).filter(DocumentChecklist.id == payload.checklist_id, DocumentChecklist.user_id == user.id).first()
        if chk:
            rows = [["Document", "Category", "Mandatory", "Status"]]
            for it in chk.items:
                rows.append([it.document_name, it.category, "Yes" if it.is_mandatory else "Optional", it.status])
            sections.append({"heading": f"Document Checklist: {chk.title}", "rows": rows})

    if payload.application_id:
        app = db.query(ApplicationRecord).filter(ApplicationRecord.id == payload.application_id, ApplicationRecord.user_id == user.id).first()
        if app:
            sections.append({
                "heading": "Application Preparation Record (User-Managed)",
                "text": f"Scheme: {app.scheme_name_snapshot} | Status: {app.status} | Ref: {app.reference_number or 'None'} | Notes: {app.notes or ''}",
            })

    if not sections:
        saved = db.query(SavedScheme).filter(SavedScheme.user_id == user.id).all()
        rows = [["Saved Scheme", "Jurisdiction", "Limit", "Status"]]
        for sv in saved:
            if sv.scheme:
                rows.append([sv.scheme.short_name, sv.scheme.jurisdiction, sv.scheme.financial_limit_display or "See portal", sv.scheme.verification_status])
                if sv.scheme.official_application_url:
                    sources.append({"title": sv.scheme.short_name, "url": sv.scheme.official_application_url, "status": sv.scheme.verification_status})
        sections.append({
            "heading": "Citizen Guidance Summary",
            "text": f"Prepared for {user.full_name}. Saved schemes count: {len(saved)}.",
            "rows": rows if len(rows) > 1 else None,
        })

    # Deduplicate sources
    dedup_sources = []
    seen = set()
    for src in sources:
        if src["url"] and src["url"] not in seen:
            seen.add(src["url"])
            dedup_sources.append(src)

    title = payload.title or f"JanSeva {payload.report_type.replace('_', ' ').title()}"
    filename = f"janseva_report_{user.id}_{int(time.time())}.pdf"
    pdf_path = generate_pdf_report(
        report_filename=filename,
        title=title,
        report_type=payload.report_type,
        user_name=user.full_name,
        summary_sections=sections,
        sources=dedup_sources,
        language=payload.language,
    )

    rep = GeneratedReport(
        user_id=user.id,
        report_type=payload.report_type,
        title=title,
        file_path=str(pdf_path),
        language=payload.language,
        summary_data={"sections_count": len(sections), "sources_count": len(dedup_sources)},
    )
    db.add(rep)
    db.add(
        Notification(
            user_id=user.id,
            title="Report generated",
            message=f"PDF report '{title}' is ready for download.",
            category="report",
            related_url="/reports",
        )
    )
    db.commit()
    db.refresh(rep)
    return {"id": rep.id, "title": rep.title, "report_type": rep.report_type, "created_at": rep.created_at.isoformat()}


@router.get("/api/reports/{report_id}/download")
def download_report(report_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rep = db.query(GeneratedReport).filter(GeneratedReport.id == report_id, GeneratedReport.user_id == user.id).first()
    if not rep:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found")
    p = Path(rep.file_path)
    if not p.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="PDF file missing on disk")
    return FileResponse(path=str(p), media_type="application/pdf", filename=p.name)


# --- NOTIFICATIONS ---

@router.get("/api/notifications")
def list_notifications(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(Notification).filter(Notification.user_id == user.id).order_by(Notification.created_at.desc()).limit(30).all()
    return [
        {
            "id": n.id,
            "title": n.title,
            "message": n.message,
            "category": n.category,
            "related_url": n.related_url,
            "is_read": n.is_read,
            "created_at": n.created_at.isoformat(),
        }
        for n in rows
    ]


@router.post("/api/notifications/{notif_id}/read")
def mark_notification_read(notif_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    n = db.query(Notification).filter(Notification.id == notif_id, Notification.user_id == user.id).first()
    if not n:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
    n.is_read = True
    db.commit()
    return {"id": n.id, "is_read": True}
