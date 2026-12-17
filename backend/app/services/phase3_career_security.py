"""Phase 3 Career/Education Studio, RTI Communication Helper & Security Pro (TOTP 2FA, API Keys, Privacy)."""
import base64
import hashlib
import io
import json
import secrets
from datetime import datetime, timezone
from typing import Any, Dict, List
import pyotp
import qrcode
from sqlalchemy.orm import Session
from app.models import (
    APIKey,
    ApplicationRecord,
    BusinessProject,
    ChatSession,
    CitizenCommunication,
    DocumentChecklist,
    EligibilityAssessment,
    SavedScheme,
    SecurityIncident,
    SecuritySession,
    UploadedDocument,
    User,
    UserTwoFactor,
)
from app.security.auth import redact_sensitive_identifiers
from app.services.document_intel import _get_vault_fernet

CAREER_PROGRAMS_DIRECTORY = [
    {
        "title": "National Career Service (NCS)",
        "category": "Job Matching & Career Counselling",
        "portal": "https://www.ncs.gov.in",
        "fee": "Free (₹0)",
        "highlights": "Verified central employment exchange, resume builder, career centres, and job fairs.",
    },
    {
        "title": "National Apprenticeship Promotion Scheme (NAPS)",
        "category": "Apprenticeships & Stipend",
        "portal": "https://www.apprenticeshipindia.gov.in",
        "fee": "Free (₹0)",
        "highlights": "On-the-job industrial training across designated and optional trades with stipend support.",
    },
    {
        "title": "Pradhan Mantri Kaushal Vikas Yojana (PMKVY 4.0)",
        "category": "Short-Term Skill Certification",
        "portal": "https://www.skillindiadigital.gov.in",
        "fee": "Free via accredited centres (confirm eligibility)",
        "highlights": "NSQF-aligned short-term skilling and Recognition of Prior Learning (RPL).",
    },
    {
        "title": "National Scholarship Portal (NSP)",
        "category": "Central Scholarships",
        "portal": "https://scholarships.gov.in",
        "fee": "Free (₹0)",
        "highlights": "Pre-matric, post-matric, and merit-cum-means central scholarships via One-Time Registration (OTR).",
    },
    {
        "title": "MahaDBT Scholarship Portal (Maharashtra)",
        "category": "State Scholarships",
        "portal": "https://mahadbt.maharashtra.gov.in",
        "fee": "Free (₹0)",
        "highlights": "Maharashtra state post-matric, EBC, OBC/VJNT/SC/ST scholarships.",
    },
]

EXAM_CALENDAR_INFO = [
    {"exam": "UPSC Civil Services / Central Exams", "portal": "https://upsc.gov.in", "schedule_status": "Check annual UPSC calendar directly on upsc.gov.in"},
    {"exam": "Staff Selection Commission (SSC)", "portal": "https://ssc.gov.in", "schedule_status": "Check active notifications on ssc.gov.in"},
    {"exam": "MPSC (Maharashtra Public Service Commission)", "portal": "https://mpsc.gov.in", "schedule_status": "Check state exam schedule on mpsc.gov.in"},
    {"exam": "IBPS Banking Recruitment", "portal": "https://www.ibps.in", "schedule_status": "Check IBPS official calendar on ibps.in"},
]


def build_resume_and_cover_letter(
    full_name: str,
    location: str,
    education: str,
    skills: List[str],
    experience_summary: str,
    target_role: str,
) -> Dict[str, Any]:
    clean_name = redact_sensitive_identifiers(full_name)
    clean_skills = ", ".join(s.strip() for s in skills if s.strip()) or "Communication, MS Office, Problem Solving"
    resume_md = (
        f"# {clean_name}\n"
        f"{location}\n\n"
        f"## Target Role\n{target_role}\n\n"
        f"## Education\n{education}\n\n"
        f"## Key Skills\n{clean_skills}\n\n"
        f"## Experience & Practical Work\n{redact_sensitive_identifiers(experience_summary)}\n\n"
        "---\n*Draft prepared via JanSeva AI Career Studio from user-confirmed facts only.*"
    )
    cover_letter = (
        f"Date: {datetime.now(timezone.utc).strftime('%Y-%m-%d')}\n\n"
        "To The Hiring Manager,\n\n"
        f"Subject: Application for {target_role}\n\n"
        f"Dear Hiring Team,\n\n"
        f"I am writing to express my interest in the {target_role} opportunity. With my background in {education} "
        f"and hands-on capabilities in {clean_skills}, I look forward to contributing reliably to your team.\n\n"
        f"Background Highlight: {redact_sensitive_identifiers(experience_summary)}\n\n"
        f"Sincerely,\n{clean_name}\n{location}"
    )
    return {"resume_markdown": resume_md, "cover_letter_text": cover_letter}


def build_interview_practice(target_role: str) -> Dict[str, Any]:
    questions = [
        {"q": f"Tell us how your background prepares you for {target_role}.", "focus": "Clear 60-second summary of factual skills & achievements."},
        {"q": "Describe a problem you solved with limited resources.", "focus": "STAR structure: Situation, Task, Action, Result."},
        {"q": "How do you ensure accuracy when handling citizen or customer documentation?", "focus": "Verification mindset and attention to detail."},
        {"q": "Why are you interested in this public-sector / MSME / industry role?", "focus": "Alignment with organization goals."},
    ]
    return {"target_role": target_role, "questions": questions}


def build_rti_draft(authority_name: str, subject: str, applicant_name: str, applicant_address: str, queries: List[str], language: str = "en") -> str:
    q_lines = "\n".join(f"{i+1}. {redact_sensitive_identifiers(q)}" for i, q in enumerate(queries) if q.strip())
    return (
        f"Application under the Right to Information Act, 2005 (Draft Template)\n"
        f"To,\nThe Central/State Public Information Officer (PIO),\n{authority_name}\n\n"
        f"Subject: Request for Information regarding {subject}\n\n"
        f"Sir/Madam,\n\n"
        f"Under the provisions of the RTI Act, 2005, I, {applicant_name} (Address: {applicant_address}), "
        f"respectfully request the following factual information:\n\n"
        f"{q_lines}\n\n"
        f"Note on Official Submission: Submit this draft manually on https://rtionline.gov.in (₹10 fee for Central authorities; BPL exempt with valid proof) or the relevant State RTI portal.\n\n"
        f"Yours faithfully,\n{applicant_name}\n"
        f"[Language: {language} | Prepared as an informational draft via JanSeva AI — review before submission]"
    )


def setup_user_totp(db: Session, user: User) -> Dict[str, Any]:
    fernet = _get_vault_fernet()
    secret = pyotp.random_base32()
    encrypted = fernet.encrypt(secret.encode("utf-8")).decode("utf-8")

    rec = db.query(UserTwoFactor).filter(UserTwoFactor.user_id == user.id).first()
    if rec:
        rec.totp_secret_encrypted = encrypted
        rec.is_enabled = False
    else:
        rec = UserTwoFactor(user_id=user.id, totp_secret_encrypted=encrypted, is_enabled=False, backup_codes_hash=[])
        db.add(rec)
    db.commit()

    uri = pyotp.totp.TOTP(secret).provisioning_uri(name=user.email, issuer_name="JanSeva AI")
    img = qrcode.make(uri)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    qr_b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return {
        "provisioning_uri": uri,
        "manual_secret": secret,
        "qr_png_data_url": f"data:image/png;base64,{qr_b64}",
        "is_enabled": False,
    }


def verify_and_enable_totp(db: Session, user: User, otp_code: str) -> Dict[str, Any]:
    rec = db.query(UserTwoFactor).filter(UserTwoFactor.user_id == user.id).first()
    if not rec:
        return {"ok": False, "detail": "2FA setup not initiated"}
    fernet = _get_vault_fernet()
    secret = fernet.decrypt(rec.totp_secret_encrypted.encode("utf-8")).decode("utf-8")
    totp = pyotp.TOTP(secret)
    if not totp.verify(otp_code.strip(), valid_window=1):
        return {"ok": False, "detail": "Invalid 6-digit authenticator code"}
    rec.is_enabled = True
    db.commit()
    return {"ok": True, "is_enabled": True}


def create_scoped_api_key(db: Session, user: User, name: str, scopes: List[str]) -> Dict[str, Any]:
    raw_secret = f"jsv_{secrets.token_urlsafe(24)}"
    prefix = raw_secret[:12]
    key_hash = hashlib.sha256(raw_secret.encode("utf-8")).hexdigest()
    rec = APIKey(
        user_id=user.id,
        name=name.strip()[:120],
        key_prefix=prefix,
        key_hash=key_hash,
        scopes=scopes or ["read:schemes"],
        is_active=True,
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return {
        "id": rec.id,
        "name": rec.name,
        "key_prefix": rec.key_prefix,
        "plaintext_key_once": raw_secret,
        "scopes": rec.scopes,
        "warning": "Copy this API key now. Only its SHA-256 hash is stored on the server.",
    }


def export_user_privacy_bundle(db: Session, user: User) -> Dict[str, Any]:
    return {
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "user": {"id": user.id, "email": user.email, "full_name": user.full_name, "is_demo": user.is_demo},
        "saved_schemes_count": db.query(SavedScheme).filter(SavedScheme.user_id == user.id).count(),
        "eligibility_assessments_count": db.query(EligibilityAssessment).filter(EligibilityAssessment.user_id == user.id).count(),
        "document_checklists_count": db.query(DocumentChecklist).filter(DocumentChecklist.user_id == user.id).count(),
        "uploaded_documents": [
            {"id": d.id, "filename": d.original_filename, "category": d.document_category, "uploaded_at": d.uploaded_at.isoformat()}
            for d in db.query(UploadedDocument).filter(UploadedDocument.user_id == user.id).all()
        ],
        "applications": [
            {"id": a.id, "scheme": a.scheme_name_snapshot, "status": a.status, "ref": a.reference_number}
            for a in db.query(ApplicationRecord).filter(ApplicationRecord.user_id == user.id).all()
        ],
        "chat_sessions_count": db.query(ChatSession).filter(ChatSession.user_id == user.id).count(),
        "business_projects_count": db.query(BusinessProject).filter(BusinessProject.user_id == user.id).count(),
        "communications_count": db.query(CitizenCommunication).filter(CitizenCommunication.user_id == user.id).count(),
    }
