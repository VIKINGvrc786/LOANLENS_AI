
from datetime import datetime
from decimal import Decimal, InvalidOperation


def safe_decimal(value):
    """Safely convert a value into Decimal."""
    if value is None or isinstance(value, dict):
        return None

    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return None


def format_money(value):
    """Format a numeric value as Indian currency."""
    number = safe_decimal(value)

    if number is None:
        return "Not available"

    return f"₹{number:,.2f}"


def safe_value(value):
    """Convert values safely into readable text."""
    if value is None:
        return "Not available"

    if isinstance(value, Decimal):
        return str(value)

    return str(value)


def generate_clarity_report(
    kfs,
    agreement,
    findings,
    emi,
    scenario=None,
    explanation=None
):
    """
    Generate the LoanLens AI Loan Clarity Report.

    Compatible with the existing app.py call:

    generate_clarity_report(
        kfs_details,
        agreement_details,
        findings,
        emi,
        scenario,
        explanation
    )
    """

    scenario = scenario or {}
    explanation = explanation or {}

    # --------------------------------------------------
    # FINANCIAL SCENARIO
    # --------------------------------------------------

    principal = scenario.get("principal")
    annual_rate = scenario.get("annual_rate")
    tenure = scenario.get("tenure_months")

    scenario_emi = scenario.get("emi", emi)
    total_repayment = scenario.get("total_repayment")
    total_interest = scenario.get("total_interest")

    # --------------------------------------------------
    # REPORT HEADER
    # --------------------------------------------------

    lines = [
        "# LoanLens AI — Loan Clarity Report",
        "",
        f"**Generated:** {datetime.now().strftime('%d %B %Y, %I:%M %p')}",
        "",
        "**Report Type:** Hackathon Prototype",
        "",
        "This report provides an informational review "
        "of the uploaded loan documents.",
        "",
        "---",
        "",
        "## 1. Loan Overview",
        "",
        f"- Loan Amount: {format_money(kfs.get('loan_amount'))}",
        f"- Annual Interest Rate: {safe_value(kfs.get('interest_rate'))}%",
        f"- Loan Tenure: {safe_value(kfs.get('tenure_months'))} months",
        f"- Estimated Monthly EMI: {format_money(emi)}",
        "",
        "## 2. Financial Scenario",
        "",
        f"- Principal: {format_money(principal)}",
        f"- Annual Interest Rate: {safe_value(annual_rate)}%",
        f"- Tenure: {safe_value(tenure)} months",
        f"- Estimated EMI: {format_money(scenario_emi)}",
        f"- Estimated Total Repayment: {format_money(total_repayment)}",
        f"- Estimated Total Interest: {format_money(total_interest)}",
        "",
        "Calculation assumption: Fixed annual interest rate "
        "and monthly reducing-balance method.",
        "",
        "Fees, taxes, insurance and other charges are excluded "
        "unless explicitly included in the calculation.",
        "",
        "## 3. Document Verification",
        ""
    ]

    # --------------------------------------------------
    # DOCUMENT COMPARISON
    # --------------------------------------------------

    for item in findings:

        lines.extend([
            f"### {item.get('field', 'Financial Field')}",
            "",
            f"- Status: {item.get('status', 'Unknown')}",
            f"- KFS Value: {safe_value(item.get('kfs_value'))}",
            f"- KFS Source Page: {item.get('kfs_page') or 'Unknown'}",
            f"- Agreement Value: {safe_value(item.get('agreement_value'))}",
            f"- Agreement Source Page: {item.get('agreement_page') or 'Unknown'}",
            f"- Finding: {item.get('message', 'No explanation available.')}",
            ""
        ])

    # --------------------------------------------------
    # EXPLANATION ENGINE
    # --------------------------------------------------

    lines.extend([
        "## 4. Plain-Language Loan Explanation",
        ""
    ])

    summary = explanation.get("summary", [])

    if isinstance(summary, list):
        for message in summary:
            lines.append(f"- {message}")

    elif isinstance(summary, str):
        lines.append(summary)

    lines.extend([
        "",
        "## 5. Questions to Ask Your Lender",
        ""
    ])

    questions = explanation.get("lender_questions", [])

    if questions:
        for index, question in enumerate(questions, start=1):
            lines.append(f"{index}. {question}")
    else:
        lines.append(
            "Please confirm that the terms in the KFS "
            "and loan agreement are the final applicable terms."
        )

    # --------------------------------------------------
    # IMPORTANT CLARIFICATION
    # --------------------------------------------------

    lines.extend([
        "",
        "## 6. Important Clarification",
        "",
        explanation.get(
            "overall_message",
            "A potential mismatch is not proof of fraud, "
            "error or illegality. Confirm differences directly "
            "with your lender."
        ),
        "",
        "## 7. Limitations",
        "",
        "- This is a hackathon prototype.",
        "- Extraction accuracy depends on PDF quality and layout.",
        "- Only supported loan fields are compared.",
        "- A potential mismatch is not proof of wrongdoing.",
        "- This report does not approve or reject a loan.",
        "- This report does not replace official lender disclosures.",
        "- This report is not professional financial or legal advice.",
        "",
        "---",
        "",
        "**LoanLens AI**",
        "",
        "See every detail. Understand every commitment."
    ])

    # --------------------------------------------------
    # RETURN REPORT
    # --------------------------------------------------

    return "\n".join(lines)
