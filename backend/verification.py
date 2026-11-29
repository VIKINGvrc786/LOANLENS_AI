from decimal import Decimal, InvalidOperation

# key: (borrower-facing label, value type)
FIELDS = {
    "loan_amount": ("Loan amount", "currency"),
    "net_disbursed_amount": ("Net amount disbursed", "currency"),
    "interest_rate": ("Annual interest rate", "percentage"),
    "apr": ("Annual Percentage Rate (APR)", "percentage"),
    "interest_type": ("Interest rate type", "category"),
    "tenure_months": ("Loan tenure", "months"),
    "emi": ("Monthly EMI", "currency"),
    "processing_fee": ("Processing fee", "currency"),
    "processing_fee_percentage": ("Processing fee rate", "percentage"),
    "insurance_premium": ("Insurance premium", "currency"),
    "stamp_duty": ("Stamp duty", "currency"),
    "documentation_fee": ("Documentation fee", "currency"),
    "foreclosure_charge": ("Foreclosure charge", "currency"),
    "foreclosure_charge_percentage": ("Foreclosure charge rate", "percentage"),
    "prepayment_charge": ("Prepayment charge", "currency"),
    "prepayment_charge_percentage": ("Prepayment charge rate", "percentage"),
    "penal_charge": ("Penal charge", "currency"),
    "penal_charge_percentage": ("Penal charge rate", "percentage"),
    "late_payment_fee": ("Late payment fee", "currency"),
    "late_payment_fee_percentage": ("Late payment fee rate", "percentage"),
    "bounce_charge": ("Cheque/NACH bounce charge", "currency"),
}


def _to_decimal(value):
    if value is None or isinstance(value, bool):
        raise InvalidOperation
    return Decimal(str(value))


def _compare_values(left, right, value_type):
    if value_type == "category":
        return str(left).strip().casefold() == str(right).strip().casefold(), None
    left_decimal = _to_decimal(left)
    right_decimal = _to_decimal(right)
    difference = abs(left_decimal - right_decimal)
    return difference == 0, difference


def compare_loan_documents(kfs, agreement):
    """
    Compare supported personal-loan terms across a KFS and agreement.

    MATCH = extracted values agree.
    POTENTIAL_MISMATCH = extracted values differ.
    INCOMPLETE = one or both values are unavailable or unusable.

    A potential mismatch is a prompt for clarification, not proof of fraud,
    lender error, or which document legally controls.
    """
    if not isinstance(kfs, dict) or not isinstance(agreement, dict):
        raise TypeError("kfs and agreement must be dictionaries.")

    findings = []
    for field, (label, value_type) in FIELDS.items():
        left = kfs.get(field)
        right = agreement.get(field)
        left_page = kfs.get(f"{field}_page")
        right_page = agreement.get(f"{field}_page")
        difference = None

        if left is None or right is None:
            status = "INCOMPLETE"
            message = (
                "A comparable value was not extracted from both documents. "
                "Check the original documents before drawing a conclusion."
            )
        else:
            try:
                matches, difference = _compare_values(left, right, value_type)
                if matches:
                    status = "MATCH"
                    message = "Both documents contain matching extracted values."
                else:
                    status = "POTENTIAL_MISMATCH"
                    message = (
                        "The extracted values differ. Ask the lender to clarify "
                        "which term applies and confirm it in writing."
                    )
            except (InvalidOperation, ValueError, TypeError):
                status = "INCOMPLETE"
                difference = None
                message = (
                    "The extracted values could not be compared reliably. "
                    "Check the original document text."
                )

        findings.append({
            "field": label,
            "key": field,
            "value_type": value_type,
            "status": status,
            "kfs_value": left,
            "agreement_value": right,
            "kfs_page": left_page,
            "agreement_page": right_page,
            "difference": difference,
            "message": message,
        })
    return findings
