
from decimal import Decimal, InvalidOperation


def safe_decimal(value):
    """Safely convert a value to Decimal."""
    if value is None:
        return None

    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return None


def format_value(value, value_type):
    """Format values according to their actual financial type."""
    if value is None:
        return "Not available"

    number = safe_decimal(value)

    if number is None:
        return str(value)

    if value_type == "currency":
        return f"₹{number:,.2f}"

    if value_type == "percentage":
        return f"{number:,.2f}%"

    if value_type == "months":
        return f"{int(number)} months"

    return str(number)


def generate_explanations(
    kfs,
    agreement,
    findings,
    scenario=None
):
    """
    Generate offline, rule-based explanations.

    The fourth argument accepts the scenario dictionary
    supplied by the current app.py.
    """

    scenario = scenario or {}

    # Extract financial values from the scenario dictionary.
    emi = scenario.get("emi")
    total_repayment = scenario.get("total_repayment")
    total_interest = scenario.get("total_interest")

    matches = [
        item for item in findings
        if item.get("status") == "MATCH"
    ]

    mismatches = [
        item for item in findings
        if item.get("status") == "POTENTIAL_MISMATCH"
    ]

    incomplete = [
        item for item in findings
        if item.get("status") == "INCOMPLETE"
    ]

    # --------------------------------------------------
    # SUMMARY
    # --------------------------------------------------

    summary = []

    summary.append(
        f"LoanLens AI compared {len(findings)} supported "
        "financial fields across the uploaded documents."
    )

    summary.append(
        f"{len(matches)} field(s) match between the KFS "
        "and loan agreement."
    )

    if mismatches:
        summary.append(
            f"{len(mismatches)} potential difference(s) "
            "were identified. Please clarify these with your lender."
        )

    if incomplete:
        summary.append(
            f"{len(incomplete)} field(s) contain missing "
            "information in one or both documents."
        )

    if not mismatches and not incomplete:
        summary.append(
            "All supported fields checked by LoanLens AI match."
        )

    # --------------------------------------------------
    # MISMATCH EXPLANATIONS
    # --------------------------------------------------

    lender_questions = []

    for item in mismatches:

        field = item.get("field", "Loan information")
        value_type = item.get("value_type", "unknown")

        kfs_value = format_value(
            item.get("kfs_value"),
            value_type
        )

        agreement_value = format_value(
            item.get("agreement_value"),
            value_type
        )

        summary.append(
            f"{field}: The KFS shows {kfs_value}, "
            f"while the agreement shows {agreement_value}."
        )

        lender_questions.append(
            f"Your KFS shows {kfs_value} for {field.lower()}, "
            f"while your loan agreement shows {agreement_value}. "
            "Which value applies to my loan? Please confirm "
            "the applicable amount or term in writing."
        )

    # --------------------------------------------------
    # INCOMPLETE INFORMATION
    # --------------------------------------------------

    for item in incomplete:

        field = item.get("field", "Loan information")

        lender_questions.append(
            f"Could you clarify the {field.lower()} and "
            "show where the final applicable value is "
            "mentioned in my loan documents?"
        )

    # --------------------------------------------------
    # FINANCIAL SCENARIO
    # --------------------------------------------------

    if emi is not None:

        emi_value = safe_decimal(emi)

        if emi_value is not None:
            summary.append(
                f"Estimated EMI under the selected scenario: "
                f"₹{emi_value:,.2f} per month."
            )

    if total_repayment is not None:

        repayment_value = safe_decimal(total_repayment)

        if repayment_value is not None:
            summary.append(
                f"Estimated total repayment: "
                f"₹{repayment_value:,.2f}."
            )

    if total_interest is not None:

        interest_value = safe_decimal(total_interest)

        if interest_value is not None:
            summary.append(
                f"Estimated total interest: "
                f"₹{interest_value:,.2f}."
            )

    # --------------------------------------------------
    # GENERAL LENDER QUESTION
    # --------------------------------------------------

    if not lender_questions:
        lender_questions.append(
            "Please confirm that the terms mentioned in "
            "the KFS and loan agreement are the final "
            "terms applicable to my loan."
        )

    # --------------------------------------------------
    # FINAL EXPLANATION
    # --------------------------------------------------

    overall_message = (
        "LoanLens AI provides an informational review of "
        "the uploaded documents. A potential mismatch is "
        "not proof of fraud, error or illegality. Always "
        "confirm important differences directly with "
        "your lender."
    )

    return {
        "summary": summary,
        "overall_message": overall_message,
        "lender_questions": lender_questions
    }
