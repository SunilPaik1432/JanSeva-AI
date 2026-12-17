import os
import re
import shutil
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from cryptography.fernet import Fernet
from fastapi import HTTPException, UploadFile, status
from PIL import Image, ImageOps
from pypdf import PdfReader
import pytesseract
from app.core.config import get_settings
from app.security.auth import redact_sensitive_identifiers, sanitize_untrusted_text

settings = get_settings()

ALLOWED_MIME_TYPES = {
    "application/pdf": ".pdf",
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "text/plain": ".txt",
}


def find_tesseract_cmd() -> Optional[str]:
    on_path = shutil.which("tesseract")
    if on_path:
        return on_path
    candidates = [
        Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Tesseract-OCR" / "tesseract.exe",
        Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe"),
        Path(r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe"),
    ]
    for c in candidates:
        if c.exists():
            return str(c)
    return None


def _tessdata_config() -> str:
    local_tess = Path(__file__).resolve().parents[3] / ".tools" / "tessdata"
    if local_tess.exists():
        return f'--tessdata-dir "{local_tess}"'
    return ""


def get_ocr_capabilities() -> Dict[str, Any]:
    if not settings.ENABLE_OCR:
        return {"available": False, "reason": "ENABLE_OCR=false", "languages": []}
    cmd = find_tesseract_cmd()
    if not cmd:
        return {"available": False, "reason": "Tesseract binary not found", "languages": []}
    pytesseract.pytesseract.tesseract_cmd = cmd
    cfg = _tessdata_config()
    try:
        langs = pytesseract.get_languages(config=cfg)
        return {"available": True, "binary": cmd, "languages": langs}
    except Exception as exc:
        return {"available": False, "binary": cmd, "reason": str(exc)[:150], "languages": []}


def is_ocr_available() -> bool:
    return bool(get_ocr_capabilities().get("available"))


def _get_vault_fernet() -> Optional[Fernet]:
    if not settings.ENABLE_DOCUMENT_VAULT:
        return None
    key_env = os.environ.get("JANSEVA_VAULT_KEY")
    if key_env:
        return Fernet(key_env.encode("utf-8"))
    key_path = Path(settings.VAULT_KEY_FILE)
    if key_path.exists():
        key_bytes = key_path.read_bytes().strip()
        return Fernet(key_bytes)
    new_key = Fernet.generate_key()
    key_path.write_bytes(new_key)
    return Fernet(new_key)


def read_stored_document_bytes(stored_path: Path) -> bytes:
    raw = stored_path.read_bytes()
    if stored_path.suffix == ".enc":
        fernet = _get_vault_fernet()
        if not fernet:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Vault encryption key unavailable")
        return fernet.decrypt(raw)
    return raw


def validate_and_store_upload(file: UploadFile, user_id: int) -> Tuple[Path, str, int, str]:
    raw_name = os.path.basename(file.filename or "document.bin")
    safe_orig = re.sub(r"[^A-Za-z0-9._-]", "_", raw_name)[:120] or "document"
    mime = (file.content_type or "").split(";")[0].strip().lower()

    if mime not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file type. Allowed: PDF, PNG, JPEG, TXT.",
        )

    content = file.file.read()
    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    if len(content) == 0 or len(content) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File must be between 1 byte and {settings.MAX_UPLOAD_MB} MB.",
        )

    ext = ALLOWED_MIME_TYPES[mime]
    user_dir = settings.upload_path / f"user_{user_id}"
    user_dir.mkdir(parents=True, exist_ok=True)

    fernet = _get_vault_fernet()
    if fernet:
        stored_name = f"{uuid.uuid4().hex}{ext}.enc"
        payload = fernet.encrypt(content)
    else:
        stored_name = f"{uuid.uuid4().hex}{ext}"
        payload = content

    dest_path = (user_dir / stored_name).resolve()
    if not str(dest_path).startswith(str(user_dir.resolve())):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid upload path")

    dest_path.write_bytes(payload)
    return dest_path, safe_orig, len(content), mime


def extract_document_safely(
    file_path: Path,
    mime_type: str,
    ocr_lang: str = "eng",
) -> Dict[str, Any]:
    caps = get_ocr_capabilities()
    ocr_ready = bool(caps.get("available"))
    raw_bytes = read_stored_document_bytes(file_path)

    # Write temp unencrypted copy only in memory / temp buffer when needed
    if mime_type == "application/pdf":
        import io
        try:
            reader = PdfReader(io.BytesIO(raw_bytes))
            pages_text = [(page.extract_text() or "") for page in reader.pages[:15]]
            raw_text = "\n".join(pages_text).strip()
            sanitized = sanitize_untrusted_text(raw_text, max_len=6000)
            detected = _detect_safe_metadata(raw_text)
            detected["page_count"] = len(reader.pages)
            return {
                "method": "pypdf_local",
                "extracted_text_redacted": sanitized or "[No extractable text found in PDF; scanned PDF requires OCR.]",
                "detected_fields": detected,
                "ocr_available": ocr_ready,
                "encrypted_at_rest": file_path.suffix == ".enc",
                "notes": "Sensitive identifiers automatically redacted; stored encrypted at rest." if file_path.suffix == ".enc" else "Sensitive identifiers redacted.",
            }
        except Exception as exc:
            return {
                "method": "pypdf_error",
                "extracted_text_redacted": f"[PDF extraction failed: {str(exc)[:150]}]",
                "detected_fields": {},
                "ocr_available": ocr_ready,
                "encrypted_at_rest": file_path.suffix == ".enc",
                "notes": "Could not parse PDF locally.",
            }

    if mime_type == "text/plain":
        raw_text = raw_bytes.decode("utf-8", errors="ignore")
        sanitized = sanitize_untrusted_text(raw_text, max_len=6000)
        return {
            "method": "plain_text_local",
            "extracted_text_redacted": sanitized,
            "detected_fields": _detect_safe_metadata(raw_text),
            "ocr_available": ocr_ready,
            "encrypted_at_rest": file_path.suffix == ".enc",
            "notes": "Sensitive identifiers redacted automatically.",
        }

    # PNG / JPEG OCR
    if not ocr_ready:
        return {
            "method": "image_metadata_only",
            "extracted_text_redacted": "[Tesseract OCR unavailable in environment; confirm image details manually.]",
            "detected_fields": {"file_type": mime_type, "ocr_status": "unavailable"},
            "ocr_available": False,
            "encrypted_at_rest": file_path.suffix == ".enc",
            "notes": caps.get("reason", "OCR unavailable"),
        }

    installed_langs: List[str] = caps.get("languages", [])
    requested_langs = [l.strip() for l in ocr_lang.split("+") if l.strip()]
    usable_langs = [l for l in requested_langs if l in installed_langs]
    if not usable_langs:
        usable_langs = ["eng"] if "eng" in installed_langs else installed_langs[:1]
    lang_arg = "+".join(usable_langs) if usable_langs else "eng"
    missing_langs = [l for l in requested_langs if l not in installed_langs]

    import io
    try:
        img = Image.open(io.BytesIO(raw_bytes))
        img = ImageOps.exif_transpose(img)
        gray = ImageOps.grayscale(img)
        enhanced = ImageOps.autocontrast(gray)
        ocr_text = pytesseract.image_to_string(enhanced, lang=lang_arg, config=_tessdata_config()).strip()
        sanitized = sanitize_untrusted_text(ocr_text, max_len=6000)
        detected = _detect_safe_metadata(ocr_text)
        detected["ocr_language_used"] = lang_arg
        if missing_langs:
            detected["missing_traineddata"] = missing_langs
        return {
            "method": f"tesseract_ocr_{lang_arg}",
            "extracted_text_redacted": sanitized or "[OCR completed but no readable text was detected.]",
            "detected_fields": detected,
            "ocr_available": True,
            "encrypted_at_rest": file_path.suffix == ".enc",
            "notes": (
                f"Extracted with local Tesseract OCR ({lang_arg})."
                + (f" Missing traineddata for: {','.join(missing_langs)}." if missing_langs else "")
            ),
        }
    except Exception as exc:
        return {
            "method": "tesseract_error",
            "extracted_text_redacted": f"[OCR error: {str(exc)[:160]}]",
            "detected_fields": {},
            "ocr_available": True,
            "encrypted_at_rest": file_path.suffix == ".enc",
            "notes": "Image OCR failed.",
        }


def classify_and_validate_document(text: str, user_full_name: Optional[str] = None) -> Dict[str, Any]:
    """Deterministic document classification & consistency check (never claims forgery detection)."""
    lower = (text or "").lower()
    indicators: List[str] = []

    if any(k in lower for k in ("marksheet", "semester", "cgpa", "percentage", "board examination")):
        category = "marksheet"
        indicators.append("Academic grade/marksheet terms detected")
    elif any(k in lower for k in ("bonafide", "degree", "university", "college", "scholarship")):
        category = "education_certificate"
        indicators.append("Educational enrollment/certificate terms detected")
    elif any(k in lower for k in ("udyam", "gstin", "enterprise", "msme", "shop act")):
        category = "business_registration"
        indicators.append("MSME/business registration terms detected")
    elif any(k in lower for k in ("income certificate", "annual income", "tehsildar", "salary")):
        category = "income_document"
        indicators.append("Income certification terms detected")
    elif any(k in lower for k in ("domicile", "residence", "utility bill", "ration card")):
        category = "address_document"
        indicators.append("Address/domicile terms detected")
    elif any(k in lower for k in ("project report", "capital expenditure", "machinery", "dpr")):
        category = "project_report"
        indicators.append("Business project report terms detected")
    elif any(k in lower for k in ("application form", "applicant name", "declaration")):
        category = "application_form"
        indicators.append("Application form structure detected")
    elif len(lower.strip()) < 20:
        category = "unknown"
    else:
        category = "other"

    findings: List[str] = []
    if len((text or "").strip()) < 25 or text.startswith("[No extractable") or text.startswith("[Tesseract OCR unavailable"):
        status_label = "LOW_EXTRACTION_QUALITY"
        findings.append("Extracted text is too short or unreadable; manual review required.")
    else:
        dates = re.findall(r"\b\d{2}[/-]\d{2}[/-]\d{4}\b|\b\d{4}-\d{2}-\d{2}\b", text)
        if not dates:
            findings.append("No standard DD/MM/YYYY or YYYY-MM-DD date visible.")
        if user_full_name:
            first_token = user_full_name.split()[0].lower()
            if len(first_token) > 2 and first_token not in lower:
                findings.append(f"Account holder name '{first_token}' not visibly matched in extracted text.")
        if any("not visibly matched" in f for f in findings):
            status_label = "POTENTIAL_INCONSISTENCY"
        elif findings:
            status_label = "MISSING_INFORMATION"
        else:
            status_label = "CHECK_PASSED"
            findings.append("Basic text completeness checks passed. Confirm officially before submission.")

    return {
        "predicted_category": category,
        "visible_indicators": indicators or ["No strong keyword indicator matched"],
        "uncertainty_label": "Heuristic classification — user confirmation required",
        "validation_status": status_label,
        "findings": findings,
        "disclaimer": "JanSeva AI checks text completeness only and does NOT authenticate official documents or detect forgeries.",
    }


def _detect_safe_metadata(text: str) -> Dict[str, Any]:
    fields: Dict[str, Any] = {}
    if not text:
        return fields
    lower = text.lower()
    if "udyam" in lower:
        fields["mentions_udyam"] = True
    if "income" in lower:
        fields["mentions_income_certificate"] = True
    if "domicile" in lower or "maharashtra" in lower:
        fields["mentions_domicile_or_maharashtra"] = True
    if "bonafide" in lower or "marksheet" in lower or "scholarship" in lower:
        fields["mentions_education_record"] = True
    if redact_sensitive_identifiers(text) != text:
        fields["sensitive_identifiers_redacted"] = True
    return fields
