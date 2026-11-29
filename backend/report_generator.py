"""Multilingual Markdown and PDF report generator for LoanLens AI."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal, InvalidOperation
import html
import io

import pymupdf

from backend.explanation_engine import format_value, get_localized_field_label
from backend.font_manager import build_pdf_font_config
from backend.i18n import (
    DEFAULT_LANGUAGE,
    format_localized_datetime,
    get_language_info,
    get_translation_section,
    normalize_language_code,
    t,
)


def safe_decimal(value):
    """Safely convert a value into Decimal."""
    if value is None or isinstance(value, dict) or isinstance(value, bool):
        return None

    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return None


def format_money(value, lang: str = DEFAULT_LANGUAGE):
    """Format a numeric value as Indian currency without changing its value."""
    number = safe_decimal(value)
    if number is None:
        return t("ui.not_available", lang=lang)
    return f"₹{number:,.2f}"


def safe_value(value, lang: str = DEFAULT_LANGUAGE):
    """Convert values safely into readable text."""
    if value is None:
        return t("ui.not_available", lang=lang)
    if isinstance(value, Decimal):
        return str(value)
    return str(value)


def _localize_status(status: str | None, lang: str) -> str:
    if not status:
        return t("ui.page_unknown", lang=lang)
    key = f"status.{status}"
    translated = t(key, lang=lang)
    return translated if translated != key else str(status)


def _localize_finding_message(status: str | None, fallback: str | None, lang: str) -> str:
    if status in {"MATCH", "POTENTIAL_MISMATCH", "INCOMPLETE"}:
        return t(f"status.{status}_message", lang=lang)
    return fallback or t("ui.not_available", lang=lang)


def _format_rate(value, lang: str) -> str:
    dec = safe_decimal(value)
    if dec is None:
        return t("ui.not_available", lang=lang)
    return f"{dec}%"


def _format_tenure(value, lang: str) -> str:
    dec = safe_decimal(value)
    if dec is None:
        return t("ui.not_available", lang=lang)
    return t("ui.months_unit", lang=lang, value=int(dec))


def generate_clarity_report(
    kfs,
    agreement,
    findings,
    emi,
    scenario=None,
    explanation=None,
    lang: str = DEFAULT_LANGUAGE,
    borrower_note: str | None = None,
):
    """Generate the LoanLens AI Loan Clarity Report in Markdown for ``lang``."""
    lang_code = normalize_language_code(lang)
    kfs = kfs or {}
    agreement = agreement or {}
    findings = findings or []
    scenario = scenario or {}
    explanation = explanation or {}

    principal = scenario.get("principal")
    annual_rate = scenario.get("annual_rate")
    tenure = scenario.get("tenure_months")

    scenario_emi = scenario.get("emi", emi)
    total_repayment = scenario.get("total_repayment")
    total_interest = scenario.get("total_interest")

    lang_info = get_language_info(lang_code)
    generated_str = format_localized_datetime(datetime.now(), lang=lang_code)

    lines = [
        f"# {t('report.title', lang=lang_code)}",
        "",
        f"**{t('report.generated', lang=lang_code)}:** {generated_str}",
        "",
        f"**{t('report.language', lang=lang_code)}:** {lang_info['native_name']} ({lang_info['name']})",
        "",
        f"**{t('report.report_type', lang=lang_code)}**",
        "",
        t("report.intro", lang=lang_code),
        "",
    ]

    if borrower_note and borrower_note.strip():
        lines.extend([
            f"**{t('report.borrower_note_title', lang=lang_code)}:** {borrower_note.strip()}",
            "",
        ])

    lines.extend([
        "---",
        "",
        f"## {t('report.section_overview', lang=lang_code)}",
        "",
        f"- {t('report.loan_amount', lang=lang_code)}: {format_money(kfs.get('loan_amount'), lang=lang_code)}",
        f"- {t('report.interest_rate', lang=lang_code)}: {_format_rate(kfs.get('interest_rate'), lang=lang_code)}",
        f"- {t('report.tenure', lang=lang_code)}: {_format_tenure(kfs.get('tenure_months'), lang=lang_code)}",
        f"- {t('report.estimated_emi', lang=lang_code)}: {format_money(emi, lang=lang_code)}",
        "",
        f"## {t('report.section_scenario', lang=lang_code)}",
        "",
        f"- {t('report.principal', lang=lang_code)}: {format_money(principal, lang=lang_code)}",
        f"- {t('report.interest_rate', lang=lang_code)}: {_format_rate(annual_rate, lang=lang_code)}",
        f"- {t('report.tenure', lang=lang_code)}: {_format_tenure(tenure, lang=lang_code)}",
        f"- {t('report.scenario_emi', lang=lang_code)}: {format_money(scenario_emi, lang=lang_code)}",
        f"- {t('report.total_repayment', lang=lang_code)}: {format_money(total_repayment, lang=lang_code)}",
        f"- {t('report.total_interest', lang=lang_code)}: {format_money(total_interest, lang=lang_code)}",
        "",
        t("report.assumption_1", lang=lang_code),
        "",
        t("report.assumption_2", lang=lang_code),
        "",
        f"## {t('report.section_verification', lang=lang_code)}",
        "",
    ])

    for item in findings:
        field_label = get_localized_field_label(item, lang=lang_code)
        value_type = item.get("value_type", "unknown")
        status_code = item.get("status")
        kfs_val = format_value(item.get("kfs_value"), value_type, lang=lang_code)
        agr_val = format_value(item.get("agreement_value"), value_type, lang=lang_code)
        unknown_page = t("ui.page_unknown", lang=lang_code)

        lines.extend([
            f"### {field_label}",
            "",
            f"- {t('report.status_label', lang=lang_code)}: {_localize_status(status_code, lang_code)}",
            f"- {t('report.kfs_value_label', lang=lang_code)}: {kfs_val}",
            f"- {t('report.kfs_page_label', lang=lang_code)}: {item.get('kfs_page') or unknown_page}",
            f"- {t('report.agreement_value_label', lang=lang_code)}: {agr_val}",
            f"- {t('report.agreement_page_label', lang=lang_code)}: {item.get('agreement_page') or unknown_page}",
            f"- {t('report.finding_label', lang=lang_code)}: {_localize_finding_message(status_code, item.get('message'), lang_code)}",
            "",
        ])

    lines.extend([
        f"## {t('report.section_explanation', lang=lang_code)}",
        "",
    ])

    summary = explanation.get("summary", [])
    if isinstance(summary, list):
        for message in summary:
            lines.append(f"- {message}")
    elif isinstance(summary, str):
        lines.append(summary)

    lines.extend([
        "",
        f"## {t('report.section_questions', lang=lang_code)}",
        "",
    ])

    questions = explanation.get("lender_questions", [])
    if questions:
        for index, question in enumerate(questions, start=1):
            lines.append(f"{index}. {question}")
    else:
        lines.append(t("explanations.question_default", lang=lang_code))

    glossary = get_translation_section("glossary", lang=lang_code)
    if isinstance(glossary, dict) and glossary:
        lines.extend([
            "",
            f"## {t('report.section_glossary', lang=lang_code)}",
            "",
        ])
        for entry in glossary.values():
            if isinstance(entry, dict):
                lines.append(f"- **{entry.get('term', '')}:** {entry.get('meaning', '')}")

    lines.extend([
        "",
        f"## {t('report.section_clarification', lang=lang_code)}",
        "",
        explanation.get("overall_message") or t("explanations.overall_message", lang=lang_code),
        "",
        f"## {t('report.section_limitations', lang=lang_code)}",
        "",
        *[f"- {t(f'report.limitation_{i}', lang=lang_code)}" for i in range(1, 8)],
        "",
        "---",
        "",
        "**LoanLens AI**",
        "",
        t("ui.tagline", lang=lang_code),
    ])

    return "\n".join(lines)


def _esc(text: object) -> str:
    return html.escape(str(text), quote=True)


def _status_badge_class(status: str | None) -> str:
    if status == "MATCH":
        return "badge-match"
    if status == "POTENTIAL_MISMATCH":
        return "badge-mismatch"
    return "badge-incomplete"


def _build_report_html(
    kfs: dict,
    agreement: dict,
    findings: list[dict],
    emi,
    scenario: dict,
    explanation: dict,
    lang_code: str,
    borrower_note: str | None,
) -> str:
    """Build clean HTML for ``pymupdf.Story`` multi-page PDF generation."""
    principal = scenario.get("principal")
    annual_rate = scenario.get("annual_rate")
    tenure = scenario.get("tenure_months")
    scenario_emi = scenario.get("emi", emi)
    total_repayment = scenario.get("total_repayment")
    total_interest = scenario.get("total_interest")

    lang_info = get_language_info(lang_code)
    generated_str = format_localized_datetime(datetime.now(), lang=lang_code)
    unknown_page = t("ui.page_unknown", lang=lang_code)

    note_block = ""
    if borrower_note and borrower_note.strip():
        note_block = (
            f'<div class="note-box"><b>{_esc(t("report.borrower_note_title", lang=lang_code))}:</b> '
            f'{_esc(borrower_note.strip())}</div>'
        )

    verification_rows = []
    for item in findings:
        field_label = get_localized_field_label(item, lang=lang_code)
        value_type = item.get("value_type", "unknown")
        status_code = item.get("status")
        status_label = _localize_status(status_code, lang_code)
        badge_cls = _status_badge_class(status_code)
        kfs_val = format_value(item.get("kfs_value"), value_type, lang=lang_code)
        agr_val = format_value(item.get("agreement_value"), value_type, lang=lang_code)
        kfs_p = item.get("kfs_page") or unknown_page
        agr_p = item.get("agreement_page") or unknown_page
        finding_msg = _localize_finding_message(status_code, item.get("message"), lang_code)

        verification_rows.append(
            "<tr>"
            f"<td><b>{_esc(field_label)}</b><div class='subnote'>{_esc(finding_msg)}</div></td>"
            f"<td><span class='{badge_cls}'>{_esc(status_label)}</span></td>"
            f"<td>{_esc(kfs_val)}</td>"
            f"<td>{_esc(agr_val)}</td>"
            f"<td>{_esc(kfs_p)} / {_esc(agr_p)}</td>"
            "</tr>"
        )

    summary_items = explanation.get("summary", [])
    if isinstance(summary_items, str):
        summary_items = [summary_items]
    summary_html = "".join(f"<li>{_esc(msg)}</li>" for msg in summary_items)

    questions = explanation.get("lender_questions", []) or [
        t("explanations.question_default", lang=lang_code)
    ]
    questions_html = "".join(f"<li>{_esc(q)}</li>" for q in questions)

    glossary = get_translation_section("glossary", lang=lang_code)
    glossary_html = ""
    if isinstance(glossary, dict):
        glossary_items = "".join(
            f"<li><b>{_esc(entry.get('term', ''))}:</b> {_esc(entry.get('meaning', ''))}</li>"
            for entry in glossary.values()
            if isinstance(entry, dict)
        )
        if glossary_items:
            glossary_html = (
                f"<h2>{_esc(t('report.section_glossary', lang=lang_code))}</h2>"
                f"<ul>{glossary_items}</ul>"
            )

    limitations_html = "".join(
        f"<li>{_esc(t(f'report.limitation_{i}', lang=lang_code))}</li>"
        for i in range(1, 8)
    )

    overall_msg = explanation.get("overall_message") or t(
        "explanations.overall_message", lang=lang_code
    )

    return f"""<!DOCTYPE html>
<html lang="{_esc(lang_code)}">
<head><meta charset="utf-8"></head>
<body>
  <div class="header-box">
    <h1>{_esc(t("report.title", lang=lang_code))}</h1>
    <p class="meta">
      <b>{_esc(t("report.generated", lang=lang_code))}:</b> {_esc(generated_str)} &nbsp;|&nbsp;
      <b>{_esc(t("report.language", lang=lang_code))}:</b> {_esc(lang_info["native_name"])} ({_esc(lang_info["name"])})
    </p>
    <p>{_esc(t("report.intro", lang=lang_code))}</p>
    {note_block}
  </div>

  <h2>{_esc(t("report.section_overview", lang=lang_code))}</h2>
  <table class="kv-table">
    <tr><th>{_esc(t("report.loan_amount", lang=lang_code))}</th><td>{_esc(format_money(kfs.get("loan_amount"), lang=lang_code))}</td></tr>
    <tr><th>{_esc(t("report.interest_rate", lang=lang_code))}</th><td>{_esc(_format_rate(kfs.get("interest_rate"), lang=lang_code))}</td></tr>
    <tr><th>{_esc(t("report.tenure", lang=lang_code))}</th><td>{_esc(_format_tenure(kfs.get("tenure_months"), lang=lang_code))}</td></tr>
    <tr><th>{_esc(t("report.estimated_emi", lang=lang_code))}</th><td><b>{_esc(format_money(emi, lang=lang_code))}</b></td></tr>
  </table>

  <h2>{_esc(t("report.section_scenario", lang=lang_code))}</h2>
  <table class="kv-table">
    <tr><th>{_esc(t("report.principal", lang=lang_code))}</th><td>{_esc(format_money(principal, lang=lang_code))}</td></tr>
    <tr><th>{_esc(t("report.interest_rate", lang=lang_code))}</th><td>{_esc(_format_rate(annual_rate, lang=lang_code))}</td></tr>
    <tr><th>{_esc(t("report.tenure", lang=lang_code))}</th><td>{_esc(_format_tenure(tenure, lang=lang_code))}</td></tr>
    <tr><th>{_esc(t("report.scenario_emi", lang=lang_code))}</th><td><b>{_esc(format_money(scenario_emi, lang=lang_code))}</b></td></tr>
    <tr><th>{_esc(t("report.total_repayment", lang=lang_code))}</th><td>{_esc(format_money(total_repayment, lang=lang_code))}</td></tr>
    <tr><th>{_esc(t("report.total_interest", lang=lang_code))}</th><td>{_esc(format_money(total_interest, lang=lang_code))}</td></tr>
  </table>
  <p class="caption">{_esc(t("report.assumption_1", lang=lang_code))} {_esc(t("report.assumption_2", lang=lang_code))}</p>

  <h2>{_esc(t("report.section_verification", lang=lang_code))}</h2>
  <table>
    <tr>
      <th>{_esc(t("report.col_field", lang=lang_code))}</th>
      <th>{_esc(t("report.col_status", lang=lang_code))}</th>
      <th>{_esc(t("report.col_kfs", lang=lang_code))}</th>
      <th>{_esc(t("report.col_agreement", lang=lang_code))}</th>
      <th>{_esc(t("report.col_pages", lang=lang_code))}</th>
    </tr>
    {"".join(verification_rows)}
  </table>

  <h2>{_esc(t("report.section_explanation", lang=lang_code))}</h2>
  <ul>{summary_html}</ul>

  <h2>{_esc(t("report.section_questions", lang=lang_code))}</h2>
  <ol>{questions_html}</ol>

  {glossary_html}

  <h2>{_esc(t("report.section_clarification", lang=lang_code))}</h2>
  <div class="callout">{_esc(overall_msg)}</div>

  <h2>{_esc(t("report.section_limitations", lang=lang_code))}</h2>
  <ul>{limitations_html}</ul>

  <div class="footer">
    <b>LoanLens AI</b> — {_esc(t("ui.tagline", lang=lang_code))}
  </div>
</body>
</html>"""


def generate_clarity_report_pdf(
    kfs,
    agreement,
    findings,
    emi,
    scenario=None,
    explanation=None,
    lang: str = DEFAULT_LANGUAGE,
    borrower_note: str | None = None,
) -> bytes:
    """Generate a regional-script-safe, multi-page PDF report as bytes."""
    lang_code = normalize_language_code(lang)
    kfs = kfs or {}
    agreement = agreement or {}
    findings = findings or []
    scenario = scenario or {}
    explanation = explanation or {}

    archive, font_css = build_pdf_font_config()
    font_family = '"LoanLensIndic", sans-serif' if font_css else "sans-serif"

    user_css = f"""
    {font_css}
    body {{
        font-family: {font_family};
        font-size: 9.5pt;
        line-height: 1.45;
        color: #0f172a;
    }}
    .header-box {{
        border-bottom: 1.5px solid #0f4c81;
        padding-bottom: 8px;
        margin-bottom: 12px;
    }}
    h1 {{
        font-size: 15.5pt;
        color: #0f172a;
        margin: 0 0 6px 0;
    }}
    h2 {{
        font-size: 11.5pt;
        color: #0f4c81;
        margin: 14px 0 6px 0;
        border-bottom: 1px solid #e2e8f0;
        padding-bottom: 3px;
    }}
    .meta {{
        font-size: 8.5pt;
        color: #475569;
        margin: 0 0 6px 0;
    }}
    .note-box {{
        background-color: #f8fafc;
        border-left: 3px solid #0f4c81;
        padding: 6px 9px;
        margin-top: 6px;
        font-size: 9pt;
    }}
    .caption {{
        font-size: 8.4pt;
        color: #475569;
        margin-top: 4px;
    }}
    table {{
        width: 100%;
        border-collapse: collapse;
        margin: 6px 0 8px 0;
        font-size: 8.8pt;
    }}
    th, td {{
        border: 1px solid #e2e8f0;
        padding: 5px 6px;
        text-align: left;
        vertical-align: top;
    }}
    th {{
        background-color: #f8fafc;
        color: #0f172a;
    }}
    .kv-table th {{
        width: 42%;
        color: #334155;
    }}
    .subnote {{
        font-size: 7.8pt;
        color: #475569;
        margin-top: 2px;
    }}
    .badge-match {{
        color: #166534;
        font-weight: bold;
    }}
    .badge-mismatch {{
        color: #9a3412;
        font-weight: bold;
    }}
    .badge-incomplete {{
        color: #0f4c81;
        font-weight: bold;
    }}
    .callout {{
        background-color: #f8fafc;
        border-left: 3px solid #0f4c81;
        padding: 7px 10px;
        margin: 6px 0;
    }}
    ul, ol {{
        margin: 4px 0 8px 18px;
        padding: 0;
    }}
    li {{
        margin-bottom: 4px;
    }}
    .footer {{
        margin-top: 14px;
        padding-top: 6px;
        border-top: 1px solid #e2e8f0;
        font-size: 8.5pt;
        color: #475569;
    }}
    """

    html_content = _build_report_html(
        kfs=kfs,
        agreement=agreement,
        findings=findings,
        emi=emi,
        scenario=scenario,
        explanation=explanation,
        lang_code=lang_code,
        borrower_note=borrower_note,
    )

    story = pymupdf.Story(html=html_content, user_css=user_css, archive=archive)
    buffer = io.BytesIO()
    writer = pymupdf.DocumentWriter(buffer)
    page_rect = pymupdf.paper_rect("a4")
    content_rect = pymupdf.Rect(38, 40, page_rect.width - 38, page_rect.height - 40)

    more = 1
    page_count = 0
    max_pages = 50
    while more and page_count < max_pages:
        device = writer.begin_page(page_rect)
        more, filled = story.place(content_rect)
        story.draw(device, None)
        writer.end_page()
        page_count += 1
        if pymupdf.Rect(filled).is_empty:
            break

    writer.close()
    return buffer.getvalue()
