
from decimal import Decimal, InvalidOperation

from backend.loan_extractor import COMPARABLE_MONEY_FIELDS, FIELD_LABELS


def _safe_decimal(value):
    """Convert a value to Decimal without raising on bad input."""
    if value is None:
        return None

    try:
        result = Decimal(str(value))

        if not result.is_finite():
            return None

        return result

    except (InvalidOperation, ValueError, TypeError):
        return None


def compare_loan_documents(kfs, agreement):
    """
    Compare monetary loan terms found in the KFS and agreement.

    Compatibility:
    - Retains the original finding keys expected by app.py.
    - Only compares monetary values because the current UI displays
      every difference using the ₹ symbol.
    - APR and percentage fields are extracted separately but are not
      included here until the UI can display percentage differences.
    """

    kfs = kfs or {}
    agreement = agreement or {}

    findings = []

    for field in COMPARABLE_MONEY_FIELDS:
        label = FIELD_LABELS[field]

        kfs_value = kfs.get(field)
        agreement_value = agreement.get(field)

        kfs_page = kfs.get(f"{field}_page")
        agreement_page = agreement.get(f"{field}_page")

        kfs_number = _safe_decimal(kfs_value)
        agreement_number = _safe_decimal(agreement_value)

        if kfs_number is None or agreement_number is None:
            status = "INCOMPLETE"
            message = (
                "A comparable monetary amount was not extracted "
                "from both documents. Check the original documents."
            )

        elif kfs_number == agreement_number:
            status = "MATCH"
            message = "Both documents contain matching monetary values."

        else:
            status = "POTENTIAL_MISMATCH"
            message = (
                "Different monetary values found. "
                "Please confirm the applicable amount with the lender."
            )

        findings.append({
            "field": label,
            "status": status,
            "kfs_value": kfs_value,
            "agreement_value": agreement_value,
            "kfs_page": kfs_page,
            "agreement_page": agreement_page,
            "message": message
        })

    return findings
