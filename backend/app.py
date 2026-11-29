"""Streamlit frontend for LoanLens AI with Indian regional language support."""

from decimal import Decimal
import sys
from pathlib import Path

import streamlit as st

# Ensure project root is importable when run via `streamlit run backend/app.py`
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.explanation_engine import (
    format_value,
    generate_explanations,
    get_localized_field_label,
)
from backend.financial_engine import calculate_emi
from backend.i18n import (
    DEFAULT_LANGUAGE,
    LANGUAGE_CODES,
    format_language_option,
    get_translation_section,
    normalize_language_code,
    parse_localized_number,
    t,
)
from backend.loan_extractor import extract_loan_details
from backend.pdf_processor import extract_text_from_pdf
from backend.qa_engine import answer_loan_question
from backend.report_generator import (
    generate_clarity_report,
    generate_clarity_report_pdf,
)
from backend.verification import compare_loan_documents


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="LoanLens AI",
    layout="wide",
)


# ==================================================
# SESSION STATE INITIALIZATION
# ==================================================

if "language" not in st.session_state:
    st.session_state.language = DEFAULT_LANGUAGE

if "verification_findings" not in st.session_state:
    st.session_state.verification_findings = None

if "verification_signature" not in st.session_state:
    st.session_state.verification_signature = None

if "calculator_signature" not in st.session_state:
    st.session_state.calculator_signature = None

if "qa_question" not in st.session_state:
    st.session_state.qa_question = ""

if "borrower_note" not in st.session_state:
    st.session_state.borrower_note = ""


# ==================================================
# DESIGN SYSTEM & REGIONAL TYPOGRAPHY CSS
# ==================================================

st.markdown(
    """
    <style>
    :root {
        --ll-bg: #F3F7FB;
        --ll-surface: #FFFFFF;
        --ll-surface-soft: #F8FBFE;
        --ll-border: #E2EAF2;
        --ll-border-strong: #C7D6E5;
        --ll-text: #10243A;
        --ll-text-muted: #5B6F83;
        --ll-accent: #12649A;
        --ll-accent-deep: #0B426B;
        --ll-teal: #16A6A0;
        --ll-radius: 15px;
        --ll-shadow: 0 8px 24px rgba(18, 54, 82, 0.07);
        --ll-shadow-hover: 0 12px 30px rgba(18, 54, 82, 0.11);
    }

    html, body, [class*="css"] {
        font-family: "Nirmala UI", "Noto Sans", "Noto Sans Devanagari",
                     "Noto Sans Gujarati", "Noto Sans Bengali",
                     "Noto Sans Tamil", "Noto Sans Telugu",
                     "Noto Sans Kannada", "Noto Sans Malayalam",
                     "Noto Sans Gurmukhi", "Noto Sans Oriya",
                     "Segoe UI", system-ui, -apple-system, sans-serif;
        color: var(--ll-text);
    }

    .stApp {
        background:
            radial-gradient(ellipse at 8% 0%, rgba(22, 166, 160, 0.07), transparent 32rem),
            radial-gradient(ellipse at 95% 8%, rgba(18, 100, 154, 0.07), transparent 34rem),
            var(--ll-bg);
    }

    .stAppHeader {
        background: rgba(243, 247, 251, 0.86);
        backdrop-filter: blur(12px);
    }

    .main .block-container {
        max-width: 1180px;
        padding-top: 2.1rem;
        padding-bottom: 4rem;
        padding-left: 2rem;
        padding-right: 2rem;
    }

    h1 {
        font-size: clamp(1.9rem, 3vw, 2.45rem) !important;
        font-weight: 800 !important;
        line-height: 1.18 !important;
        letter-spacing: -0.035em !important;
        color: #102E49 !important;
        margin-bottom: 0.3rem !important;
    }

    h2 {
        font-size: 1.42rem !important;
        font-weight: 750 !important;
        line-height: 1.3 !important;
        letter-spacing: -0.025em !important;
        color: #123B5A !important;
        margin-top: 0.55rem !important;
        margin-bottom: 0.65rem !important;
    }

    h3 {
        font-size: 1.08rem !important;
        font-weight: 700 !important;
        line-height: 1.4 !important;
        color: #1C4969 !important;
        margin-bottom: 0.4rem !important;
    }

    p, li {
        line-height: 1.62;
        color: #29445C;
    }

    [data-testid="stCaptionContainer"] p {
        color: var(--ll-text-muted);
        font-size: 0.88rem;
        line-height: 1.5;
    }

    hr {
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent, #C9D9E7 12%, #C9D9E7 88%, transparent);
        margin: 2rem 0;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #FFFFFF 0%, #F5FAFD 100%);
        border-right: 1px solid var(--ll-border);
    }

    [data-testid="stSidebar"] ul {
        list-style: none;
        padding-left: 0;
        margin: 0.35rem 0 0;
    }

    [data-testid="stSidebar"] li {
        margin-bottom: 0.25rem;
    }

    [data-testid="stSidebar"] a {
        display: block;
        padding: 0.58rem 0.72rem;
        border-radius: 10px;
        color: #24445F !important;
        text-decoration: none;
        font-size: 0.91rem;
        font-weight: 600;
        transition: background 0.18s ease, color 0.18s ease, transform 0.18s ease;
    }

    [data-testid="stSidebar"] a:hover {
        background: #EAF5FA;
        color: var(--ll-accent) !important;
        transform: translateX(2px);
    }

    [data-testid="stMetric"] {
        background: linear-gradient(145deg, #FFFFFF 0%, #F7FBFE 100%);
        border: 1px solid var(--ll-border);
        border-radius: 16px;
        padding: 1rem 1.1rem;
        box-shadow: var(--ll-shadow);
        transition: transform 0.18s ease, box-shadow 0.18s ease;
    }

    [data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        box-shadow: var(--ll-shadow-hover);
    }

    [data-testid="stMetricLabel"] p {
        font-size: 0.84rem !important;
        font-weight: 650 !important;
        color: var(--ll-text-muted) !important;
    }

    [data-testid="stMetricValue"] {
        font-variant-numeric: tabular-nums;
        font-size: 1.48rem !important;
        font-weight: 800 !important;
        color: #123B5A !important;
        letter-spacing: -0.025em;
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        background: var(--ll-surface);
        border: 1px solid var(--ll-border) !important;
        border-radius: 16px !important;
        box-shadow: var(--ll-shadow);
        padding: 0.15rem;
    }

    [data-testid="stFileUploaderDropzone"] {
        background: linear-gradient(145deg, #FFFFFF 0%, #F6FBFE 100%);
        border: 1.5px dashed #9DBDD2;
        border-radius: 16px;
        padding: 1.15rem;
        transition: border-color 0.18s ease, background 0.18s ease;
    }

    [data-testid="stFileUploaderDropzone"]:hover {
        border-color: var(--ll-teal);
        background: #F1FBFA;
    }

    [data-testid="stExpander"] {
        background: rgba(255, 255, 255, 0.92);
        border: 1px solid var(--ll-border);
        border-radius: 13px;
        overflow: hidden;
    }

    [data-testid="stExpander"] summary {
        font-weight: 650;
        color: #1B4564;
    }

    input[type="text"],
    input[type="number"],
    textarea,
    [data-baseweb="select"] > div {
        border-radius: 11px !important;
        border-color: #C9D8E5 !important;
        font-variant-numeric: tabular-nums;
    }

    input:focus, textarea:focus {
        border-color: var(--ll-accent) !important;
        box-shadow: 0 0 0 2px rgba(18, 100, 154, 0.12) !important;
    }

    .stButton > button,
    .stDownloadButton > button,
    .stFormSubmitButton > button {
        border-radius: 11px !important;
        font-weight: 700 !important;
        font-size: 0.92rem !important;
        min-height: 2.65rem;
        height: auto !important;
        white-space: normal !important;
        line-height: 1.4 !important;
        padding: 0.58rem 1rem !important;
        box-shadow: 0 3px 10px rgba(18, 54, 82, 0.06);
        transition: transform 0.16s ease, box-shadow 0.16s ease, background 0.16s ease;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover,
    .stFormSubmitButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 16px rgba(18, 54, 82, 0.11);
    }

    .stButton > button[kind="secondary"],
    .stDownloadButton > button[kind="secondary"],
    .stFormSubmitButton > button {
        background: #FFFFFF !important;
        border: 1px solid var(--ll-border-strong) !important;
        color: #24445F !important;
    }

    .stButton > button[kind="secondary"]:hover,
    .stDownloadButton > button[kind="secondary"]:hover,
    .stFormSubmitButton > button:hover {
        background: #F0F7FB !important;
        border-color: #9BB8CC !important;
    }

    .stButton > button[kind="primary"],
    .stDownloadButton > button[kind="primary"] {
        background: linear-gradient(110deg, #12649A 0%, #0E7C91 100%) !important;
        border: 1px solid #12649A !important;
        color: #FFFFFF !important;
    }

    .stButton > button[kind="primary"]:hover,
    .stDownloadButton > button[kind="primary"]:hover {
        background: linear-gradient(110deg, #0B426B 0%, #096B78 100%) !important;
        border-color: #0B426B !important;
    }

    [data-testid="stAlert"] {
        border-radius: 13px !important;
        border-width: 1px !important;
        padding: 0.8rem 1rem;
    }

    [data-testid="stProgressBar"] > div > div {
        background: linear-gradient(90deg, #12649A, #16A6A0);
    }

    @media (max-width: 768px) {
        .main .block-container {
            padding-top: 1.2rem;
            padding-bottom: 2.5rem;
            padding-left: 1rem;
            padding-right: 1rem;
        }
        h1 { font-size: 1.7rem !important; }
        h2 { font-size: 1.22rem !important; }
        [data-testid="stMetricValue"] { font-size: 1.18rem !important; }
        [data-testid="stMetric"] { padding: 0.8rem; }
    }

    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after {
            transition-duration: 0.01ms !important;
            animation-duration: 0.01ms !important;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==================================================
# HEADER & LANGUAGE SELECTOR
# ==================================================

# Render selector first so `lang` reflects the user's choice immediately.
header_col, lang_col = st.columns([3.2, 1.4], gap="large", vertical_alignment="top")

with lang_col:
    selected_lang = st.selectbox(
        t("ui.language_label", lang=st.session_state.language),
        options=list(LANGUAGE_CODES),
        format_func=format_language_option,
        key="language",
        help=t("ui.language_help", lang=st.session_state.language),
    )

lang = normalize_language_code(selected_lang)

with header_col:
    st.title(t("ui.app_title", lang=lang))
    st.caption(t("ui.tagline", lang=lang))
    st.write(t("ui.intro", lang=lang))

with st.sidebar:
    st.subheader(t("ui.sidebar_nav_title", lang=lang))
    st.markdown(
        "\n".join([
            f"- [{t('ui.nav_upload', lang=lang)}](#upload-documents)",
            f"- [{t('ui.nav_calculator', lang=lang)}](#financial-calculator)",
            f"- [{t('ui.nav_verification', lang=lang)}](#document-verification)",
            f"- [{t('ui.nav_explanation', lang=lang)}](#understand-your-loan)",
            f"- [{t('ui.nav_qa', lang=lang)}](#ask-questions)",
            f"- [{t('ui.nav_glossary', lang=lang)}](#banking-terms)",
            f"- [{t('ui.nav_report', lang=lang)}](#download-report)",
        ])
    )
    st.divider()
    st.caption(t("ui.privacy_note_caption", lang=lang))

st.divider()


# ==================================================
# 1. DOCUMENT UPLOAD
# ==================================================

st.markdown('<a id="upload-documents"></a>', unsafe_allow_html=True)
st.header(t("ui.section_upload_header", lang=lang))
st.write(t("ui.upload_instructions", lang=lang))

col1, col2 = st.columns(2, gap="medium")

with col1:
    kfs_file = st.file_uploader(
        t("ui.upload_kfs_label", lang=lang),
        type=["pdf"],
        key="kfs",
    )

with col2:
    agreement_file = st.file_uploader(
        t("ui.upload_agreement_label", lang=lang),
        type=["pdf"],
        key="agreement",
    )

borrower_note = st.text_input(
    t("ui.borrower_note_label", lang=lang),
    placeholder=t("ui.borrower_note_placeholder", lang=lang),
    help=t("ui.borrower_note_help", lang=lang),
    key="borrower_note",
)


# ==================================================
# 2. PDF PROCESSING
# ==================================================

def process_document(uploaded_file):
    if uploaded_file is None:
        return None

    try:
        uploaded_file.seek(0)
        pages = extract_text_from_pdf(uploaded_file)

        if not any(page["text"] for page in pages):
            st.warning(
                t(
                    "ui.no_selectable_text_warning",
                    lang=lang,
                    filename=uploaded_file.name,
                )
            )

        return pages

    except Exception as error:
        st.error(t("ui.pdf_processing_failed", lang=lang, error=error))
        return None


def _render_extracted_fields(details: dict):
    """Display extracted fields with localized labels while preserving raw values."""
    for key, value in details.items():
        if key.endswith("_page") or key.endswith("_calculated"):
            continue
        page_number = details.get(f"{key}_page") or t("ui.page_unknown", lang=lang)
        label = get_localized_field_label({"key": key, "field": key}, lang=lang)
        explain = t(f"fields.{key}.explain", lang=lang)
        st.write(
            f"**{label}:** {value} "
            f"({t('ui.page_label', lang=lang, page=page_number)})"
        )
        if explain != f"fields.{key}.explain":
            st.caption(explain)


kfs_pages = process_document(kfs_file)
agreement_pages = process_document(agreement_file)

kfs_details = None
agreement_details = None


# ==================================================
# 3. KFS EXTRACTION
# ==================================================

if kfs_pages:
    kfs_details = extract_loan_details(kfs_pages)
    st.success(t("ui.kfs_processed_success", lang=lang))

    with st.expander(t("ui.view_extracted_kfs_text", lang=lang)):
        for page in kfs_pages:
            st.markdown(f"**{t('ui.page_label', lang=lang, page=page['page'])}**")
            st.text(page["text"] or t("ui.no_text_found", lang=lang))

    with st.expander(t("ui.view_extracted_kfs_fields", lang=lang)):
        if kfs_details:
            _render_extracted_fields(kfs_details)
        else:
            st.warning(t("ui.no_supported_kfs_fields", lang=lang))


# ==================================================
# 4. AGREEMENT EXTRACTION
# ==================================================

if agreement_pages:
    agreement_details = extract_loan_details(agreement_pages)
    st.success(t("ui.agreement_processed_success", lang=lang))

    with st.expander(t("ui.view_extracted_agreement_text", lang=lang)):
        for page in agreement_pages:
            st.markdown(f"**{t('ui.page_label', lang=lang, page=page['page'])}**")
            st.text(page["text"] or t("ui.no_text_found", lang=lang))

    with st.expander(t("ui.view_extracted_agreement_fields", lang=lang)):
        if agreement_details:
            _render_extracted_fields(agreement_details)
        else:
            st.warning(t("ui.no_supported_agreement_fields", lang=lang))


# ==================================================
# 5. EDITABLE FINANCIAL CALCULATOR
# ==================================================

st.divider()
st.markdown('<a id="financial-calculator"></a>', unsafe_allow_html=True)
st.header(t("ui.section_calculator_header", lang=lang))

emi = None
total_repayment = None
total_interest = None
scenario = None

required_fields = ("loan_amount", "interest_rate", "tenure_months")
has_kfs_calc_fields = bool(
    kfs_details and all(kfs_details.get(field) is not None for field in required_fields)
)

if has_kfs_calc_fields:
    st.write(t("ui.calculator_intro_kfs", lang=lang))
    try:
        original_principal = Decimal(str(kfs_details["loan_amount"]))
        original_rate = Decimal(str(kfs_details["interest_rate"]))
        original_tenure = int(kfs_details["tenure_months"])

        if (
            original_principal <= 0
            or original_rate < 0
            or original_rate > 100
            or original_tenure <= 0
        ):
            raise ValueError("Extracted loan values are invalid.")

        calculator_signature = (kfs_file.name, kfs_file.size)
        if calculator_signature != st.session_state.calculator_signature:
            st.session_state.calc_principal = float(original_principal)
            st.session_state.calc_rate = float(original_rate)
            st.session_state.calc_tenure = original_tenure
            st.session_state.calculator_signature = calculator_signature

        def reset_calculator():
            st.session_state.calc_principal = float(original_principal)
            st.session_state.calc_rate = float(original_rate)
            st.session_state.calc_tenure = original_tenure

        st.subheader(t("ui.original_loan_details", lang=lang))
        original_col1, original_col2, original_col3 = st.columns(3)
        original_col1.metric(
            t("ui.document_loan_amount", lang=lang),
            f"₹{original_principal:,.2f}",
        )
        original_col2.metric(
            t("ui.document_interest_rate", lang=lang),
            f"{original_rate}%",
        )
        original_col3.metric(
            t("ui.document_tenure", lang=lang),
            t("ui.months_unit", lang=lang, value=original_tenure),
        )
        st.caption(t("ui.original_preserved_caption", lang=lang))

        st.divider()
        st.subheader(t("ui.adjust_scenario_header", lang=lang))
        st.button(t("ui.reset_to_kfs_btn", lang=lang), on_click=reset_calculator)

        input_col1, input_col2, input_col3 = st.columns(3)
        with input_col1:
            principal = st.number_input(
                t("ui.input_loan_amount", lang=lang),
                min_value=1.0,
                max_value=1000000000.0,
                step=10000.0,
                format="%.2f",
                key="calc_principal",
            )
        with input_col2:
            annual_rate = st.number_input(
                t("ui.input_interest_rate", lang=lang),
                min_value=0.0,
                max_value=100.0,
                step=0.25,
                format="%.2f",
                key="calc_rate",
            )
        with input_col3:
            tenure_months = st.number_input(
                t("ui.input_tenure_months", lang=lang),
                min_value=1,
                max_value=600,
                step=1,
                key="calc_tenure",
            )

        emi = calculate_emi(principal, annual_rate, tenure_months)
        if Decimal(str(annual_rate)) == Decimal("0"):
            total_repayment = Decimal(str(principal))
            total_interest = Decimal("0.00")
        else:
            total_repayment = emi * int(tenure_months)
            total_interest = total_repayment - Decimal(str(principal))

        scenario = {
            "principal": Decimal(str(principal)),
            "annual_rate": Decimal(str(annual_rate)),
            "tenure_months": int(tenure_months),
            "emi": emi,
            "total_repayment": total_repayment,
            "total_interest": total_interest,
        }

        st.divider()
        st.subheader(t("ui.updated_results_header", lang=lang))
        result_col1, result_col2, result_col3 = st.columns(3)
        result_col1.metric(t("ui.estimated_monthly_emi", lang=lang), f"₹{emi:,.2f}")
        result_col2.metric(
            t("ui.estimated_total_repayment", lang=lang),
            f"₹{total_repayment:,.2f}",
        )
        result_col3.metric(
            t("ui.estimated_total_interest", lang=lang),
            f"₹{total_interest:,.2f}",
        )

        scenario_changed = (
            Decimal(str(principal)) != original_principal
            or Decimal(str(annual_rate)) != original_rate
            or int(tenure_months) != original_tenure
        )
        if scenario_changed:
            st.info(t("ui.scenario_changed_info", lang=lang))
        else:
            st.success(t("ui.scenario_matches_kfs_success", lang=lang))

        st.caption(t("ui.formula_caption", lang=lang))

    except (ValueError, ArithmeticError) as error:
        st.error(t("ui.calculation_error", lang=lang, error=error))

else:
    st.write(t("ui.calculator_intro_manual", lang=lang))
    use_manual = st.toggle(t("ui.manual_entry_toggle", lang=lang), key="use_manual_calc")

    if use_manual:
        st.caption(t("ui.manual_apply_help", lang=lang))
        m_col1, m_col2, m_col3 = st.columns(3)
        with m_col1:
            raw_principal = st.text_input(
                t("ui.manual_amount_label", lang=lang),
                value="100000",
                key="manual_principal_text",
            )
        with m_col2:
            raw_rate = st.text_input(
                t("ui.manual_rate_label", lang=lang),
                value="10.0",
                key="manual_rate_text",
            )
        with m_col3:
            raw_tenure = st.text_input(
                t("ui.manual_tenure_label", lang=lang),
                value="24",
                key="manual_tenure_text",
            )

        parsed_principal = parse_localized_number(raw_principal)
        parsed_rate = parse_localized_number(raw_rate)
        parsed_tenure = parse_localized_number(raw_tenure)

        if (
            parsed_principal is not None
            and parsed_rate is not None
            and parsed_tenure is not None
            and parsed_tenure == parsed_tenure.to_integral_value()
            and parsed_principal > 0
            and Decimal("0") <= parsed_rate <= Decimal("100")
            and 1 <= int(parsed_tenure) <= 600
        ):
            try:
                tenure_int = int(parsed_tenure)
                emi = calculate_emi(parsed_principal, parsed_rate, tenure_int)
                if parsed_rate == Decimal("0"):
                    total_repayment = parsed_principal
                    total_interest = Decimal("0.00")
                else:
                    total_repayment = emi * tenure_int
                    total_interest = total_repayment - parsed_principal

                scenario = {
                    "principal": parsed_principal,
                    "annual_rate": parsed_rate,
                    "tenure_months": tenure_int,
                    "emi": emi,
                    "total_repayment": total_repayment,
                    "total_interest": total_interest,
                }

                st.subheader(t("ui.updated_results_header", lang=lang))
                r_col1, r_col2, r_col3 = st.columns(3)
                r_col1.metric(t("ui.estimated_monthly_emi", lang=lang), f"₹{emi:,.2f}")
                r_col2.metric(
                    t("ui.estimated_total_repayment", lang=lang),
                    f"₹{total_repayment:,.2f}",
                )
                r_col3.metric(
                    t("ui.estimated_total_interest", lang=lang),
                    f"₹{total_interest:,.2f}",
                )
                st.caption(t("ui.formula_caption", lang=lang))
            except (ValueError, ArithmeticError) as error:
                st.error(t("ui.calculation_error", lang=lang, error=error))
        else:
            st.warning(t("ui.manual_invalid_input", lang=lang))
    else:
        st.info(t("ui.unlock_calculator_info", lang=lang))


# ==================================================
# 6. DOCUMENT VERIFICATION
# ==================================================

st.divider()
st.markdown('<a id="document-verification"></a>', unsafe_allow_html=True)
st.header(t("ui.section_verification_header", lang=lang))

current_signature = (
    (kfs_file.name, kfs_file.size) if kfs_file else None,
    (agreement_file.name, agreement_file.size) if agreement_file else None,
)

if current_signature != st.session_state.verification_signature:
    st.session_state.verification_findings = None
    st.session_state.verification_signature = current_signature

if kfs_details and agreement_details:
    if st.button(t("ui.verify_btn", lang=lang), type="primary"):
        st.session_state.verification_findings = compare_loan_documents(
            kfs_details,
            agreement_details,
        )

    findings = st.session_state.verification_findings
    if findings:
        matches = sum(item["status"] == "MATCH" for item in findings)
        mismatches = sum(item["status"] == "POTENTIAL_MISMATCH" for item in findings)
        incomplete = sum(item["status"] == "INCOMPLETE" for item in findings)

        metric_col1, metric_col2, metric_col3 = st.columns(3)
        metric_col1.metric(t("ui.matching_fields_metric", lang=lang), matches)
        metric_col2.metric(t("ui.potential_mismatches_metric", lang=lang), mismatches)
        metric_col3.metric(t("ui.incomplete_fields_metric", lang=lang), incomplete)

        st.subheader(t("ui.verification_results_header", lang=lang))

        for item in findings:
            with st.container(border=True):
                field_label = get_localized_field_label(item, lang=lang)
                status_code = item["status"]
                value_type = item.get("value_type", "unknown")

                st.subheader(field_label)
                field_explain = t(f"fields.{item['key']}.explain", lang=lang)
                if field_explain != f"fields.{item['key']}.explain":
                    st.caption(field_explain)

                status_msg = t(f"status.{status_code}_message", lang=lang)
                if status_code == "MATCH":
                    st.success(status_msg)
                elif status_code == "POTENTIAL_MISMATCH":
                    st.warning(status_msg)
                else:
                    st.info(status_msg)

                left, right = st.columns(2)
                kfs_display = format_value(item["kfs_value"], value_type, lang=lang)
                agr_display = format_value(item["agreement_value"], value_type, lang=lang)
                unknown_page = t("ui.page_unknown", lang=lang)

                with left:
                    st.write(f"**{t('ui.kfs_label', lang=lang)}:** {kfs_display}")
                    st.caption(
                        t(
                            "ui.kfs_page_caption",
                            lang=lang,
                            page=item["kfs_page"] or unknown_page,
                        )
                    )

                with right:
                    st.write(f"**{t('ui.agreement_label', lang=lang)}:** {agr_display}")
                    st.caption(
                        t(
                            "ui.agreement_page_caption",
                            lang=lang,
                            page=item["agreement_page"] or unknown_page,
                        )
                    )

                if status_code == "POTENTIAL_MISMATCH":
                    difference = item.get("difference")
                    if difference is not None:
                        if value_type == "currency":
                            st.error(
                                t(
                                    "ui.potential_difference_currency",
                                    lang=lang,
                                    amount=f"{difference:,.2f}",
                                )
                            )
                        elif value_type == "percentage":
                            st.error(
                                t(
                                    "ui.potential_difference_percentage",
                                    lang=lang,
                                    value=f"{difference:,.2f}",
                                )
                            )
                        elif value_type == "months":
                            st.error(
                                t(
                                    "ui.potential_difference_months",
                                    lang=lang,
                                    value=int(difference),
                                )
                            )
                        else:
                            st.error(str(difference))
                    elif value_type != "category":
                        st.warning(t("ui.difference_not_calculated", lang=lang))

        st.caption(t("ui.verification_disclaimer", lang=lang))

elif kfs_file or agreement_file:
    st.info(t("ui.upload_both_to_verify", lang=lang))
else:
    st.info(t("ui.upload_to_begin_verification", lang=lang))


# ==================================================
# 7. OFFLINE LOAN EXPLANATION ENGINE
# ==================================================

st.divider()
st.markdown('<a id="understand-your-loan"></a>', unsafe_allow_html=True)
st.header(t("ui.section_explanation_header", lang=lang))

findings = st.session_state.verification_findings
explanation = None

if kfs_details and agreement_details and findings:
    explanation = generate_explanations(
        kfs_details,
        agreement_details,
        findings,
        scenario,
        lang=lang,
    )

    st.subheader(t("ui.loan_explanation_subheader", lang=lang))
    st.info(explanation["overall_message"])

    for message in explanation["summary"]:
        st.markdown(f"- {message}")

    st.subheader(t("ui.lender_questions_subheader", lang=lang))
    for index, question in enumerate(explanation["lender_questions"], start=1):
        st.markdown(f"**{index}.** {question}")

    st.caption(t("ui.explanation_disclaimer", lang=lang))
else:
    st.info(t("ui.unlock_explanation_info", lang=lang))


# ==================================================
# 8. ASK QUESTIONS IN YOUR LANGUAGE
# ==================================================

st.divider()
st.markdown('<a id="ask-questions"></a>', unsafe_allow_html=True)
st.header(t("ui.section_qa_header", lang=lang))
st.write(t("qa.intro", lang=lang))

st.caption(t("qa.quick_questions_label", lang=lang))
quick_keys = (
    "quick_q_emi",
    "quick_q_apr",
    "quick_q_disbursed",
    "quick_q_mismatch",
    "quick_q_early",
    "quick_q_late",
)
q_cols = st.columns(3, gap="small")
for idx, q_key in enumerate(quick_keys):
    q_label = t(f"qa.{q_key}", lang=lang)
    if q_cols[idx % 3].button(q_label, key=f"btn_{q_key}", width="stretch"):
        st.session_state.qa_question = q_label

with st.form("loan_qa_form", clear_on_submit=False):
    user_question = st.text_input(
        t("qa.input_label", lang=lang),
        value=st.session_state.qa_question,
        placeholder=t("qa.input_placeholder", lang=lang),
    )
    ask_submitted = st.form_submit_button(t("qa.ask_button", lang=lang))

if ask_submitted:
    st.session_state.qa_question = user_question

active_question = (st.session_state.qa_question or "").strip()
if active_question:
    qa_result = answer_loan_question(
        active_question,
        lang=lang,
        kfs=kfs_details,
        agreement=agreement_details,
        findings=findings,
        scenario=scenario,
    )
    st.subheader(t("qa.answer_header", lang=lang))
    st.success(qa_result["answer"])
    if not qa_result["has_loan_context"]:
        st.caption(t("qa.no_docs_note", lang=lang))
elif ask_submitted:
    st.warning(t("qa.no_question_warning", lang=lang))


# ==================================================
# 9. SIMPLE GUIDE TO BANKING TERMS
# ==================================================

st.divider()
st.markdown('<a id="banking-terms"></a>', unsafe_allow_html=True)
st.header(t("ui.section_glossary_header", lang=lang))
st.write(t("ui.glossary_intro", lang=lang))

glossary_entries = get_translation_section("glossary", lang=lang)
if isinstance(glossary_entries, dict):
    g_cols = st.columns(2, gap="medium")
    for idx, entry in enumerate(glossary_entries.values()):
        if isinstance(entry, dict):
            with g_cols[idx % 2]:
                with st.container(border=True):
                    st.markdown(f"**{entry.get('term', '')}**")
                    st.write(entry.get("meaning", ""))


# ==================================================
# 10. DOWNLOAD LOAN CLARITY REPORT (PDF & MARKDOWN)
# ==================================================

st.divider()
st.markdown('<a id="download-report"></a>', unsafe_allow_html=True)
st.header(t("ui.section_report_header", lang=lang))

can_generate_full_report = bool(
    kfs_details
    and agreement_details
    and findings
    and emi is not None
    and explanation is not None
)
can_generate_calc_report = bool(scenario is not None and emi is not None)

if can_generate_full_report or can_generate_calc_report:
    report_kfs = kfs_details or {
        "loan_amount": scenario["principal"],
        "interest_rate": scenario["annual_rate"],
        "tenure_months": scenario["tenure_months"],
    }
    report_agreement = agreement_details or {}
    report_findings = findings or []
    report_explanation = explanation or generate_explanations(
        report_kfs,
        report_agreement,
        report_findings,
        scenario,
        lang=lang,
    )

    md_report = generate_clarity_report(
        report_kfs,
        report_agreement,
        report_findings,
        emi,
        scenario,
        report_explanation,
        lang=lang,
        borrower_note=borrower_note,
    )
    pdf_report = generate_clarity_report_pdf(
        report_kfs,
        report_agreement,
        report_findings,
        emi,
        scenario,
        report_explanation,
        lang=lang,
        borrower_note=borrower_note,
    )

    st.write(t("ui.report_ready_text", lang=lang))

    dl_col1, dl_col2 = st.columns(2, gap="medium")
    with dl_col1:
        st.download_button(
            label=t("ui.download_pdf_btn", lang=lang),
            data=pdf_report,
            file_name=t("report.pdf_filename", lang=lang),
            mime="application/pdf",
            type="primary",
            width="stretch",
        )
    with dl_col2:
        st.download_button(
            label=t("ui.download_md_btn", lang=lang),
            data=md_report,
            file_name=t("report.md_filename", lang=lang),
            mime="text/markdown",
            width="stretch",
        )
else:
    st.info(t("ui.unlock_report_info", lang=lang))


# ==================================================
# 11. FOOTER
# ==================================================

st.divider()
st.caption(t("ui.footer_text", lang=lang))
