"""Local PDF Utilities (Merge, Split, Extract, Reorder, Compress, Image->PDF, Inspect, Bundle ZIP)."""
import io
import json
import time
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional
from fastapi import HTTPException, status
from PIL import Image
from pypdf import PdfReader, PdfWriter
from app.core.config import get_settings
from app.security.auth import redact_sensitive_identifiers

settings = get_settings()


def _check_pdf_signature_warning(reader: PdfReader) -> Optional[str]:
    try:
        fields = reader.get_fields() or {}
        for f in fields.values():
            if f.get("/FT") == "/Sig":
                return "Warning: Input PDF appears to contain a digital signature field. Modifying it will invalidate the signature."
    except Exception:
        return "Signature information could not be inspected. Editing may invalidate signatures."
    return None


def inspect_pdf_bytes(raw_bytes: bytes) -> Dict[str, Any]:
    try:
        reader = PdfReader(io.BytesIO(raw_bytes))
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Invalid or corrupted PDF: {str(exc)[:120]}")
    if reader.is_encrypted:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Password-protected PDFs are not bypassed by JanSeva AI.")
    meta = reader.metadata or {}
    return {
        "page_count": len(reader.pages),
        "title": redact_sensitive_identifiers(str(meta.get("/Title") or "")),
        "author": redact_sensitive_identifiers(str(meta.get("/Author") or "")),
        "producer": str(meta.get("/Producer") or ""),
        "signature_warning": _check_pdf_signature_warning(reader),
    }


def merge_pdf_bytes_list(pdf_items: List[bytes]) -> bytes:
    if len(pdf_items) < 2:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Provide at least 2 PDF files to merge.")
    writer = PdfWriter()
    for raw in pdf_items:
        reader = PdfReader(io.BytesIO(raw))
        if reader.is_encrypted:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot merge password-protected PDF.")
        for page in reader.pages:
            writer.add_page(page)
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def split_or_reorder_pdf(raw_bytes: bytes, page_numbers_1_based: List[int], compress: bool = False) -> bytes:
    reader = PdfReader(io.BytesIO(raw_bytes))
    if reader.is_encrypted:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot modify password-protected PDF.")
    total = len(reader.pages)
    if not page_numbers_1_based:
        page_numbers_1_based = list(range(1, total + 1))

    writer = PdfWriter()
    for pno in page_numbers_1_based:
        if pno < 1 or pno > total:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Page {pno} out of range (1..{total}).")
        added_page = writer.add_page(reader.pages[pno - 1])
        if compress:
            added_page.compress_content_streams()
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def images_to_pdf_bytes(image_items: List[bytes]) -> bytes:
    if not image_items:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Provide at least 1 PNG/JPEG image.")
    pil_images = []
    for raw in image_items:
        img = Image.open(io.BytesIO(raw)).convert("RGB")
        pil_images.append(img)
    out = io.BytesIO()
    pil_images[0].save(out, format="PDF", save_all=True, append_images=pil_images[1:])
    return out.getvalue()


def build_application_bundle_zip(
    user_id: int,
    title: str,
    scheme_name: str,
    checklist_items: List[Dict[str, Any]],
    selected_files: List[Dict[str, Any]],
) -> Dict[str, Any]:
    out_dir = settings.report_path / f"bundles_user_{user_id}"
    out_dir.mkdir(parents=True, exist_ok=True)
    zip_name = f"janseva_bundle_{user_id}_{int(time.time())}.zip"
    zip_path = (out_dir / zip_name).resolve()

    missing_docs = [it["document_name"] for it in checklist_items if it.get("status") == "PENDING"]
    manifest = {
        "bundle_title": title,
        "scheme_name": scheme_name,
        "included_files": [f["original_filename"] for f in selected_files],
        "missing_checklist_items": missing_docs,
        "disclaimer": "JanSeva AI citizen preparation bundle. Review every document before submitting on official .gov.in portals.",
    }

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("MANIFEST.json", json.dumps(manifest, indent=2))
        cover_lines = [
            f"JanSeva AI Application Preparation Bundle: {title}",
            f"Scheme: {scheme_name}",
            "",
            "Included Files:",
            *[f" - {f['original_filename']}" for f in selected_files],
            "",
            "Pending Checklist Documents:",
            *([f" - {m}" for m in missing_docs] or [" - None"]),
        ]
        zf.writestr("COVER_SUMMARY.txt", "\n".join(cover_lines))
        for idx, f in enumerate(selected_files, 1):
            arcname = f"documents/{idx:02d}_{f['original_filename']}"
            zf.writestr(arcname, f["bytes"])

    return {"zip_path": str(zip_path), "manifest": manifest}
