"""Generate a dynamic PDF report from the current BriefReady analysis."""

from io import BytesIO
from xml.sax.saxutils import escape
from pathlib import Path
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether,
)


FONT_PATH = Path(
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
)


DEVANAGARI_FONT_PATH = Path(
    "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf"
)


def _register_font():
    if DEVANAGARI_FONT_PATH.exists() and "BriefReadyDevanagari" not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont("BriefReadyDevanagari", str(DEVANAGARI_FONT_PATH)))
    if FONT_PATH.exists():
        if "BriefReadyFont" not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(
                TTFont("BriefReadyFont", str(FONT_PATH))
            )
        return "BriefReadyFont"
    return "Helvetica"


def _safe(value):
    if value is None or value == "":
        return "Not specified"
    text = str(value).replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.IGNORECASE)
    text = escape(text).replace("\n", "<br/>")
    if "BriefReadyDevanagari" in pdfmetrics.getRegisteredFontNames():
        text = re.sub(
            r"[\u0900-\u097f]+",
            lambda match: '<font name="BriefReadyDevanagari">' + match.group() + "</font>",
            text,
        )
    return text


def _section(title, styles, story):
    story.append(Spacer(1, 5 * mm))
    story.append(Paragraph(escape(title), styles["Heading2"]))


def _bullet_list(items, styles, empty_message="None"):
    if not items:
        items = [empty_message]

    return [
        Paragraph("• " + _safe(item), styles["BodyText"])
        for item in items
    ]


def build_pdf_report(result):
    """Return the current analysis and editable brief as PDF bytes."""

    if not isinstance(result, dict):
        raise ValueError("Analysis result must be a dictionary.")

    buffer = BytesIO()
    font = _register_font()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title="BriefReady Project Report",
        author="BriefReady",
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="BRTitle",
        parent=styles["Title"],
        fontName=font,
        fontSize=21,
        leading=27,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#243B53"),
        spaceAfter=8 * mm,
    ))

    for style_name in ("Normal", "BodyText", "Heading1", "Heading2"):
        styles[style_name].fontName = font

    styles["BodyText"].leading = 15
    styles["BodyText"].spaceAfter = 3

    styles.add(ParagraphStyle(
        name="BRTableCell",
        parent=styles["BodyText"],
        fontName=font,
        fontSize=8,
        leading=11,
        spaceAfter=0,
    ))
    styles.add(ParagraphStyle(
        name="BRTableHeader",
        parent=styles["BRTableCell"],
        textColor=colors.white,
    ))

    story = [
        Paragraph("BriefReady", styles["BRTitle"]),
        Paragraph(
            "Project Analysis and Structured Brief",
            styles["Heading2"],
        ),
        Spacer(1, 4 * mm),
    ]

    _section("Original Client Request", styles, story)
    story.extend(_bullet_list(
        [result.get("original_request", "")],
        styles,
    ))

    _section("Confirmed Requirements", styles, story)
    story.extend(_bullet_list(result.get("confirmed", []), styles))

    _section("Unclear Requirements", styles, story)
    story.extend(_bullet_list(result.get("unclear", []), styles))

    _section("Missing Information", styles, story)
    story.extend(_bullet_list(result.get("missing", []), styles))

    _section("Conflict Detection and Resolution", styles, story)
    conflicts = result.get("conflicts", [])

    if conflicts:
        rows = [["Topic", "Status", "Original statements", "Decision"]]
        for item in conflicts:
            rows.append([
                _safe(item.get("topic")),
                _safe(item.get("status")),
                _safe("; ".join(item.get("statements", []))),
                _safe(item.get("resolution") or "Not selected"),
            ])

        table = Table(rows, repeatRows=1, colWidths=[
            25 * mm, 30 * mm, 75 * mm, 40 * mm
        ])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243B53")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("FONTNAME", (0, 0), (-1, -1), font),
            ("FONTSIZE", (0, 0), (-1, -1), 7),
            ("LEADING", (0, 0), (-1, -1), 10),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                colors.white, colors.HexColor("#F1F5F8")
            ]),
            ("PADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(table)
    else:
        story.extend(_bullet_list([], styles, "No supported conflicts detected."))

    _section("Evidence Traceability", styles, story)
    evidence = result.get("evidence", [])
    if evidence:
        for item in evidence:
            label = item.get("field") or item.get("value") or item.get("source") or "Evidence"
            detail = item.get("detail", "")
            source = item.get("source")
            line = f'{item.get("status", "Evidence")}: {label} — {detail}'
            if source:
                line += f" Source: {source}"
            story.append(Paragraph("• " + _safe(line), styles["BodyText"]))
    else:
        story.extend(_bullet_list([], styles))

    _section("Client Clarification Questions", styles, story)
    questions = result.get("prioritized_questions", [])
    if questions:
        for item in questions:
            line = (
                f'[{item.get("priority", "Unspecified")}] '
                f'{item.get("question", "")} '
                f'— {item.get("reason", "")}'
            )
            story.append(Paragraph("• " + _safe(line), styles["BodyText"]))
    else:
        story.extend(_bullet_list(result.get("questions", []), styles))

    brief = result.get("project_brief", {})
    _section("Editable Project Brief", styles, story)

    brief_fields = [
        ("Project Type", "project_type"),
        ("Project Overview", "project_overview"),
        ("Budget", "budget"),
        ("Target Audience", "target_audience"),
        ("Deadline", "deadline"),
        ("Page Count", "page_count"),
        ("Technology", "technology"),
        ("Login Requirement", "login_requirement"),
        ("Features", "features"),
        ("Needs Clarification", "needs_clarification"),
    ]

    rows = [[
        Paragraph("Field", styles["BRTableHeader"]),
        Paragraph("Current value", styles["BRTableHeader"]),
    ]]
    for label, key in brief_fields:
        rows.append([
            Paragraph(_safe(label), styles["BRTableCell"]),
            Paragraph(_safe(brief.get(key)), styles["BRTableCell"]),
        ])

    table = Table(rows, colWidths=[48 * mm, 122 * mm], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243B53")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("FONTNAME", (0, 0), (-1, -1), font),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white, colors.HexColor("#F1F5F8")
        ]),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(table)

    _section("Suggested Project Deliverables", styles, story)
    deliverables = result.get("deliverables", [])
    if deliverables:
        for item in deliverables:
            status = "Completed" if item.get("completed") else "Pending"
            story.append(Paragraph(
                f'• [{status}] {_safe(item.get("name"))}',
                styles["BodyText"],
            ))
    else:
        story.extend(_bullet_list([], styles))

    doc.build(story)
    return buffer.getvalue()
