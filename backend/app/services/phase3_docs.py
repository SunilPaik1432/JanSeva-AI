"""Phase 3 Document Intelligence Pro: Diff Comparison, PDF Table Extraction, Hash Dedup, Metadata & PDF Rotation."""
import csv
import difflib
import hashlib
import io
import re
from typing import Any, Dict, List
import openpyxl
from pypdf import PdfReader, PdfWriter
from app.models import UploadedDocument, User
from app.security.auth import redact_sensitive_identifiers
from app.services.document_intel import read_stored_document_bytes


def compare_text_documents(text_a: str, text_b: str, label_a: str = "Document A", label_b: str = "Document B") -> Dict[str, Any]:
    lines_a = redact_sensitive_identifiers(text_a or "").splitlines()
    lines_b = redact_sensitive_identifiers(text_b or "").splitlines()
    diff = list(difflib.unified_diff(lines_a, lines_b, fromfile=label_a, tofile=label_b, lineterm=""))
    added = sum(1 for d in diff if d.startswith("+") and not d.startswith("+++"))
    removed = sum(1 for d in diff if d.startswith("-") and not d.startswith("---"))
    ratio = round(difflib.SequenceMatcher(None, "\n".join(lines_a), "\n".join(lines_b)).ratio() * 100, 1)
    return {
        "similarity_percent": ratio,
        "added_lines": added,
        "removed_lines": removed,
        "diff_lines": diff[:250],
    }


def extract_pdf_tables(pdf_bytes: bytes) -> Dict[str, Any]:
    """Extract structured multi-column rows cleanly from text-based PDFs."""
    reader = PdfReader(io.BytesIO(pdf_bytes))
    rows: List[List[str]] = []
    for p_idx, page in enumerate(reader.pages):
        txt = page.extract_text() or ""
        for line in txt.splitlines():
            clean = line.strip()
            if not clean:
                continue
            # Split by tab, pipe, CSV comma, or 2+ spaces
            if "|" in clean:
                cols = [c.strip() for c in clean.split("|") if c.strip()]
            elif "\t" in clean:
                cols = [c.strip() for c in clean.split("\t") if c.strip()]
            else:
                cols = [c.strip() for c in re.split(r"\s{2,}", clean) if c.strip()]
            if len(cols) >= 2:
                rows.append([redact_sensitive_identifiers(c) for c in cols])

    csv_buf = io.StringIO()
    writer = csv.writer(csv_buf)
    for r in rows:
        writer.writerow(r)

    return {
        "page_count": len(reader.pages),
        "rows_detected": len(rows),
        "rows": rows[:150],
        "csv_preview": csv_buf.getvalue()[:4000],
    }


def rows_to_xlsx_bytes(rows: List[List[str]], sheet_name: str = "Extracted Table") -> bytes:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = sheet_name
    for r in rows[:500]:
        ws.append(r)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def inspect_document_metadata_and_duplicates(db: Any, user: User) -> Dict[str, Any]:
    docs = db.query(UploadedDocument).filter(UploadedDocument.user_id == user.id).all()
    hash_map: Dict[str, List[Dict[str, Any]]] = {}
    records: List[Dict[str, Any]] = []

    for doc in docs:
        try:
            raw = read_stored_document_bytes(doc.stored_filename)
            sha = hashlib.sha256(raw).hexdigest()
        except Exception:
            raw = b""
            sha = f"missing-{doc.id}"

        pdf_meta: Dict[str, Any] = {}
        if doc.mime_type == "application/pdf" and raw:
            try:
                rdr = PdfReader(io.BytesIO(raw))
                pdf_meta["pages"] = len(rdr.pages)
                if rdr.metadata:
                    pdf_meta["author"] = str(rdr.metadata.get("/Author") or "")[:80]
                    pdf_meta["producer"] = str(rdr.metadata.get("/Producer") or "")[:80]
                    pdf_meta["title"] = str(rdr.metadata.get("/Title") or "")[:120]
            except Exception:
                pdf_meta["parse_error"] = True

        item = {
            "id": doc.id,
            "original_filename": doc.original_filename,
            "mime_type": doc.mime_type,
            "file_size_bytes": doc.file_size_bytes,
            "sha256": sha,
            "pdf_metadata": pdf_meta,
            "uploaded_at": doc.uploaded_at.isoformat(),
        }
        records.append(item)
        hash_map.setdefault(sha, []).append({"id": doc.id, "filename": doc.original_filename})

    duplicates = [
        {"sha256": h, "files": flist}
        for h, flist in hash_map.items()
        if len(flist) > 1
    ]
    return {"documents": records, "duplicate_groups": duplicates}


def rotate_pdf_bytes(pdf_bytes: bytes, angle: int = 90) -> bytes:
    allowed_angle = angle if angle in (90, 180, 270) else 90
    reader = PdfReader(io.BytesIO(pdf_bytes))
    writer = PdfWriter()
    for page in reader.pages:
        page.rotate(allowed_angle)
        writer.add_page(page)
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()
