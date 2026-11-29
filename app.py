
import streamlit as st
from decimal import Decimal

from backend.pdf_processor import extract_text_from_pdf
from backend.loan_extractor import extract_loan_details
from backend.financial_engine import calculate_emi
from backend.verification import compare_loan_documents
from backend.explanation_engine import generate_explanations
from backend.report_generator import generate_clarity_report


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="LoanLens AI",
    page_icon="🔍",
    layout="wide"
)

st.title("🔍 LoanLens AI")
st.caption("See every detail. Understand every commitment.")

st.write(
    "An AI-powered loan understanding and verification companion."
)

st.divider()


# ==================================================
# SESSION STATE
# ==================================================

if "verification_findings" not in st.session_state:
    st.session_state.verification_findings = None

if "verification_signature" not in st.session_state:
    st.session_state.verification_signature = None

if "calculator_signature" not in st.session_state:
    st.session_state.calculator_signature = None


# ==================================================
# 1. DOCUMENT UPLOAD
# ==================================================

st.header("1. Upload Loan Documents")

col1, col2 = st.columns(2)

with col1:
    kfs_file = st.file_uploader(
        "Upload Key Facts Statement (KFS)",
        type=["pdf"],
        key="kfs"
    )

with col2:
    agreement_file = st.file_uploader(
        "Upload Loan Agreement",
        type=["pdf"],
        key="agreement"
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
                f"No selectable text found in {uploaded_file.name}. "
                "This PDF may require OCR."
            )

        return pages

    except Exception as error:
        st.error(f"PDF processing failed: {error}")
        return None


kfs_pages = process_document(kfs_file)
agreement_pages = process_document(agreement_file)

kfs_details = None
agreement_details = None


# ==================================================
# 3. KFS EXTRACTION
# ==================================================

if kfs_pages:

    kfs_details = extract_loan_details(kfs_pages)

    st.success("KFS processed successfully.")

    with st.expander("View extracted KFS text"):

        for page in kfs_pages:
            st.markdown(f"**Page {page['page']}**")
            st.text(page["text"] or "No selectable text found.")

    with st.expander("View extracted KFS fields"):

        if kfs_details:

            for key, value in kfs_details.items():

                if not key.endswith("_page"):

                    page_number = kfs_details.get(
                        key + "_page",
                        "N/A"
                    )

                    st.write(
                        f"**{key}:** {value} "
                        f"(Page {page_number})"
                    )

        else:
            st.warning("No supported loan fields were extracted.")


# ==================================================
# 4. AGREEMENT EXTRACTION
# ==================================================

if agreement_pages:

    agreement_details = extract_loan_details(agreement_pages)

    st.success("Loan Agreement processed successfully.")

    with st.expander("View extracted Agreement text"):

        for page in agreement_pages:
            st.markdown(f"**Page {page['page']}**")
            st.text(page["text"] or "No selectable text found.")

    with st.expander("View extracted Agreement fields"):

        if agreement_details:

            for key, value in agreement_details.items():

                if not key.endswith("_page"):

                    page_number = agreement_details.get(
                        key + "_page",
                        "N/A"
                    )

                    st.write(
                        f"**{key}:** {value} "
                        f"(Page {page_number})"
                    )

        else:
            st.warning("No supported agreement fields were extracted.")


# ==================================================
# 5. EDITABLE FINANCIAL CALCULATOR
# ==================================================

st.divider()
st.header("2. Financial Calculator")

st.write(
    "Your original loan information is extracted from the KFS. "
    "Adjust the values to explore different repayment scenarios."
)

emi = None
total_repayment = None
total_interest = None
scenario = None

required_fields = (
    "loan_amount",
    "interest_rate",
    "tenure_months"
)

if kfs_details and all(
    kfs_details.get(field) is not None
    for field in required_fields
):

    try:

        original_principal = Decimal(
            str(kfs_details["loan_amount"])
        )

        original_rate = Decimal(
            str(kfs_details["interest_rate"])
        )

        original_tenure = int(
            kfs_details["tenure_months"]
        )

        if (
            original_principal <= 0
            or original_rate < 0
            or original_rate > 100
            or original_tenure <= 0
        ):
            raise ValueError("Extracted loan values are invalid.")

        # Initialise values only when a new KFS is uploaded.

        calculator_signature = (
            kfs_file.name,
            kfs_file.size
        )

        if calculator_signature != st.session_state.calculator_signature:

            st.session_state.calc_principal = float(original_principal)
            st.session_state.calc_rate = float(original_rate)
            st.session_state.calc_tenure = original_tenure

            st.session_state.calculator_signature = calculator_signature

        def reset_calculator():

            st.session_state.calc_principal = float(original_principal)
            st.session_state.calc_rate = float(original_rate)
            st.session_state.calc_tenure = original_tenure

        st.subheader("Original Loan Details")

        original_col1, original_col2, original_col3 = st.columns(3)

        original_col1.metric(
            "Document Loan Amount",
            f"₹{original_principal:,.2f}"
        )

        original_col2.metric(
            "Document Interest Rate",
            f"{original_rate}%"
        )

        original_col3.metric(
            "Document Tenure",
            f"{original_tenure} months"
        )

        st.caption(
            "Original document values are preserved separately "
            "from your editable calculator."
        )

        st.divider()

        st.subheader("Adjust Your Loan Scenario")

        st.button(
            "↩ Reset values to KFS",
            on_click=reset_calculator
        )

        input_col1, input_col2, input_col3 = st.columns(3)

        with input_col1:

            principal = st.number_input(
                "Loan Amount (₹)",
                min_value=1.0,
                max_value=1000000000.0,
                step=10000.0,
                format="%.2f",
                key="calc_principal"
            )

        with input_col2:

            annual_rate = st.number_input(
                "Annual Interest Rate (%)",
                min_value=0.0,
                max_value=100.0,
                step=0.25,
                format="%.2f",
                key="calc_rate"
            )

        with input_col3:

            tenure_months = st.number_input(
                "Loan Tenure (Months)",
                min_value=1,
                max_value=600,
                step=1,
                key="calc_tenure"
            )

        # Calculate EMI automatically.

        emi = calculate_emi(
            principal,
            annual_rate,
            tenure_months
        )

        if Decimal(str(annual_rate)) == Decimal("0"):

            # Avoid negative interest caused by rounding
            # when the interest rate is zero.

            total_repayment = Decimal(str(principal))
            total_interest = Decimal("0.00")

        else:

            total_repayment = emi * int(tenure_months)

            total_interest = (
                total_repayment - Decimal(str(principal))
            )

        scenario = {
            "principal": Decimal(str(principal)),
            "annual_rate": Decimal(str(annual_rate)),
            "tenure_months": int(tenure_months),
            "emi": emi,
            "total_repayment": total_repayment,
            "total_interest": total_interest
        }

        st.divider()

        st.subheader("Updated Financial Results")

        result_col1, result_col2, result_col3 = st.columns(3)

        result_col1.metric(
            "Estimated Monthly EMI",
            f"₹{emi:,.2f}"
        )

        result_col2.metric(
            "Estimated Total Repayment",
            f"₹{total_repayment:,.2f}"
        )

        result_col3.metric(
            "Estimated Total Interest",
            f"₹{total_interest:,.2f}"
        )

        scenario_changed = (
            Decimal(str(principal)) != original_principal
            or Decimal(str(annual_rate)) != original_rate
            or int(tenure_months) != original_tenure
        )

        if scenario_changed:

            st.info(
                "Adjusted scenario: these are illustrative calculations, "
                "not revised or confirmed lender terms."
            )

        else:

            st.success(
                "Calculator values match the original KFS."
            )

        st.caption(
            "Uses a fixed-rate monthly reducing-balance EMI formula. "
            "Fees, taxes and other charges are excluded. "
            "Total repayment is an estimate based on the displayed EMI."
        )

    except (ValueError, ArithmeticError) as error:

        st.error(f"Financial calculation error: {error}")

else:

    st.info(
        "Upload a readable KFS containing loan amount, "
        "annual interest rate and tenure to unlock the calculator."
    )


# ==================================================
# 6. DOCUMENT VERIFICATION
# ==================================================

st.divider()
st.header("3. Document Verification")

current_signature = (
    (kfs_file.name, kfs_file.size) if kfs_file else None,
    (agreement_file.name, agreement_file.size) if agreement_file else None
)

if current_signature != st.session_state.verification_signature:

    st.session_state.verification_findings = None
    st.session_state.verification_signature = current_signature


if kfs_details and agreement_details:

    if st.button(
        "Verify Uploaded Documents",
        type="primary"
    ):

        st.session_state.verification_findings = (
            compare_loan_documents(
                kfs_details,
                agreement_details
            )
        )

    findings = st.session_state.verification_findings

    if findings:

        matches = sum(
            item["status"] == "MATCH"
            for item in findings
        )

        mismatches = sum(
            item["status"] == "POTENTIAL_MISMATCH"
            for item in findings
        )

        incomplete = sum(
            item["status"] == "INCOMPLETE"
            for item in findings
        )

        metric_col1, metric_col2, metric_col3 = st.columns(3)

        metric_col1.metric("Matching Fields", matches)
        metric_col2.metric("Potential Mismatches", mismatches)
        metric_col3.metric("Incomplete Fields", incomplete)

        st.subheader("Verification Results")

        for item in findings:

            with st.container(border=True):

                st.subheader(item["field"])

                if item["status"] == "MATCH":

                    st.success(item["message"])

                elif item["status"] == "POTENTIAL_MISMATCH":

                    st.warning(item["message"])

                else:

                    st.info(item["message"])

                left, right = st.columns(2)

                with left:

                    st.write(f"**KFS:** {item['kfs_value']}")

                    st.caption(
                        f"KFS page {item['kfs_page'] or 'Unknown'}"
                    )

                with right:

                    st.write(
                        f"**Agreement:** {item['agreement_value']}"
                    )

                    st.caption(
                        f"Agreement page "
                        f"{item['agreement_page'] or 'Unknown'}"
                    )

                if item["status"] == "POTENTIAL_MISMATCH":

                    try:

                        difference = abs(
                            item["kfs_value"] -
                            item["agreement_value"]
                        )

                        st.error(
                            f"Potential difference: ₹{difference:,.2f}"
                        )

                    except (TypeError, ArithmeticError):

                        st.warning(
                            "The difference could not be calculated."
                        )

        st.caption(
            "Potential mismatches are not proof of fraud, "
            "error or illegality. Confirm differences with the lender."
        )

elif kfs_file or agreement_file:

    st.info(
        "Upload both documents to enable cross-document verification."
    )

else:

    st.info(
        "Upload a KFS and Loan Agreement to begin verification."
    )


# ==================================================
# 7. OFFLINE LOAN EXPLANATION ENGINE
# ==================================================

st.divider()
st.header("4. Understand Your Loan")

findings = st.session_state.verification_findings

explanation = None

if kfs_details and agreement_details and findings:

    explanation = generate_explanations(
        kfs_details,
        agreement_details,
        findings,
        scenario
    )

    st.subheader("Loan Explanation")

    st.info(explanation["overall_message"])

    for message in explanation["summary"]:

        st.markdown(f"- {message}")

    st.subheader("Questions You Can Ask Your Lender")

    for index, question in enumerate(
        explanation["lender_questions"],
        start=1
    ):

        st.markdown(f"**{index}.** {question}")

    st.caption(
        "Explanations are generated using predefined Python rules "
        "from the extracted document values. They are not legal or "
        "financial advice."
    )

else:

    st.info(
        "Upload both documents and verify them to unlock "
        "the Loan Explanation Engine."
    )


# ==================================================
# 8. DOWNLOAD LOAN CLARITY REPORT
# ==================================================

st.divider()
st.header("5. Download Loan Clarity Report")

if (
    kfs_details
    and agreement_details
    and findings
    and emi is not None
    and explanation is not None
):

    report = generate_clarity_report(
        kfs_details,
        agreement_details,
        findings,
        emi,
        scenario,
        explanation
    )

    st.write(
        "Your loan summary, financial scenario, verification "
        "findings and lender questions are ready."
    )

    st.download_button(
        label="📄 Download Loan Clarity Report",
        data=report,
        file_name="LoanLens_Clarity_Report.md",
        mime="text/markdown",
        type="primary"
    )

else:

    st.info(
        "Upload both documents and complete verification "
        "to generate your Loan Clarity Report."
    )


# ==================================================
# 9. FOOTER
# ==================================================

st.divider()

st.caption(
    "LoanLens AI | Hackathon Prototype | "
    "Informational purposes only."
)
