from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List
from html import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from app.core.config import get_settings

settings = get_settings()

DISCLAIMER = (
    "Independent Platform Disclaimer: JanSeva AI is an independent informational platform, "
    "not an official Government of India service. Final eligibility, benefit amounts, and approvals "
    "are determined solely by the respective government authorities and partner lending institutions."
)


def _safe_text(val: Any) -> str:
    """Ensure clean ASCII/Latin-safe rendering in default ReportLab Helvetica fonts (avoid broken glyphs)."""
    txt = str(val or "")
    txt = txt.replace("₹", "INR ")
    # Replace characters outside Latin-1 with readable fallback so ReportLab never prints black boxes
    safe_chars = []
    for ch in txt:
        if ord(ch) < 256:
            safe_chars.append(ch)
        else:
            safe_chars.append("?")
    return escape("".join(safe_chars), quote=False)


def generate_pdf_report(
    report_filename: str,
    title: str,
    report_type: str,
    user_name: str,
    summary_sections: List[Dict[str, Any]],
    sources: List[Dict[str, str]],
    language: str = "en",
) -> Path:
    out_dir = settings.report_path
    pdf_path = out_dir / report_filename

    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title=f"JanSeva AI - {title}",
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "JanSevaTitle",
        parent=styles["Title"],
        textColor=colors.HexColor("#0F2942"),
        fontSize=18,
        spaceAfter=6,
    )
    h2_style = ParagraphStyle(
        "JanSevaH2",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#0D6E6E"),
        fontSize=12,
        spaceBefore=10,
        spaceAfter=4,
    )
    body_style = ParagraphStyle(
        "JanSevaBody",
        parent=styles["Normal"],
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor("#1F2937"),
    )
    disclaimer_style = ParagraphStyle(
        "JanSevaDisclaimer",
        parent=styles["Normal"],
        fontSize=8.5,
        leading=11.5,
        textColor=colors.HexColor("#7C2D12"),
        backColor=colors.HexColor("#FFF7ED"),
        borderPadding=6,
    )

    story: List[Any] = []
    story.append(Paragraph("JanSeva AI - Citizen Guidance Report", title_style))
    story.append(
        Paragraph(
            f"<b>Report Title:</b> {_safe_text(title)}<br/>"
            f"<b>Report Type:</b> {_safe_text(report_type)} | <b>Prepared For:</b> {_safe_text(user_name)}<br/>"
            f"<b>Generated At (UTC):</b> {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
            body_style,
        )
    )
    if language != "en":
        story.append(Spacer(1, 4))
        story.append(
            Paragraph(
                "<i>Note: PDF export is generated in English-safe typography to prevent Devanagari glyph corruption. "
                "Multilingual HTML view is available in the web workspace.</i>",
                body_style,
            )
        )
    story.append(Spacer(1, 8))
    story.append(Paragraph(_safe_text(DISCLAIMER), disclaimer_style))
    story.append(Spacer(1, 10))

    for sec in summary_sections:
        story.append(Paragraph(_safe_text(sec.get("heading", "Details")), h2_style))
        if sec.get("text"):
            story.append(Paragraph(_safe_text(sec["text"]), body_style))
            story.append(Spacer(1, 4))
        rows = sec.get("rows")
        if rows:
            table_data = [[Paragraph(f"<b>{_safe_text(cell)}</b>", body_style) for cell in rows[0]]]
            for row in rows[1:]:
                table_data.append([Paragraph(_safe_text(cell), body_style) for cell in row])
            t = Table(table_data, repeatRows=1, hAlign="LEFT")
            t.setStyle(
                TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F2942")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ])
            )
            story.append(t)
            story.append(Spacer(1, 6))

    story.append(Paragraph("Official Sources & Verification References", h2_style))
    if sources:
        for src in sources:
            story.append(
                Paragraph(
                    f"- <b>{_safe_text(src.get('title'))}</b> [{_safe_text(src.get('status', 'UNVERIFIED'))}]: "
                    f"{_safe_text(src.get('url'))}",
                    body_style,
                )
            )
    else:
        story.append(Paragraph("Confirm scheme details directly on https://www.myscheme.gov.in.", body_style))

    doc.build(story)
    return pdf_path
