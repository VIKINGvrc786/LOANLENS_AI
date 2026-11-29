import re
from decimal import Decimal, InvalidOperation

NUMBER = r"(\d[\d,]*(?:\.\d+)?)"

# Label-led patterns reduce the risk of treating unrelated numbers as loan terms.
FIELD_PATTERNS = {
    "loan_amount": [
        rf"\b(?:sanctioned\s+loan\s+amount|loan\s+amount|principal\s+amount|amount\s+financed)\b\s*[:\-]?\s*(?:INR|Rs\.?|₹)?\s*{NUMBER}",
    ],
    "net_disbursed_amount": [
        rf"\b(?:net\s+amount\s+disbursed|net\s+disbursed\s+amount|net\s+disbursement|amount\s+credited\s+to\s+borrower)\b\s*[:\-]?\s*(?:INR|Rs\.?|₹)?\s*{NUMBER}",
    ],
    "interest_rate": [
        rf"\b(?:annual\s+)?(?:rate\s+of\s+interest|interest\s+rate|nominal\s+interest\s+rate)\b\s*[:\-]?\s*{NUMBER}\s*(?:%|percent|per\s+annum|p\.a\.)?",
    ],
    "apr": [
        rf"\b(?:annual\s+percentage\s+rate|APR)\b\s*(?:\(APR\))?\s*[:\-]?\s*{NUMBER}\s*(?:%|percent)?",
    ],
    "tenure_months": [
        r"\b(?:loan\s+tenure|repayment\s+tenure|tenure|loan\s+term)\b\s*[:\-]?\s*(\d+(?:\.\d+)?)\s*(months?|mos?|years?|yrs?)\b",
    ],
    "emi": [
        rf"\b(?:monthly\s+)?(?:EMI|equated\s+monthly\s+instalment|equated\s+monthly\s+installment|monthly\s+instalment|monthly\s+installment)\b\s*[:\-]?\s*(?:INR|Rs\.?|₹)?\s*{NUMBER}",
    ],
    "processing_fee_percentage": [
        rf"\bprocessing\s+fee\b\s*[:\-]?\s*{NUMBER}\s*(?:%|percent)(?!\w)",
    ],
    "processing_fee": [
        rf"\bprocessing\s+fee\s+amount\b\s*[:\-]?\s*(?:INR|Rs\.?|₹)?\s*{NUMBER}",
        rf"\bprocessing\s+(?:fee|charges)\b\s*[:\-]?\s*(?:INR|Rs\.?|₹)\s*{NUMBER}",
    ],
    "insurance_premium": [
        rf"\b(?:insurance\s+premium|insurance\s+charges?|premium\s+amount)\b\s*[:\-]?\s*(?:INR|Rs\.?|₹)?\s*{NUMBER}",
    ],
    "stamp_duty": [
        rf"\bstamp\s+duty\b\s*[:\-]?\s*(?:INR|Rs\.?|₹)?\s*{NUMBER}",
    ],
    "documentation_fee": [
        rf"\b(?:documentation\s+fee|document\s+charges?)\b\s*[:\-]?\s*(?:INR|Rs\.?|₹)?\s*{NUMBER}",
    ],
    "foreclosure_charge": [
        rf"\b(?:foreclosure\s+charge\s+amount|foreclosure\s+charges?|loan\s+closure\s+charges?)\b\s*[:\-]?\s*(?:INR|Rs\.?|₹)\s*{NUMBER}(?!\s*%)",
    ],
    "foreclosure_charge_percentage": [
        rf"\b(?:foreclosure\s+charges?|loan\s+closure\s+charges?)\b\s*[:\-]?\s*{NUMBER}\s*(?:%|percent)(?!\w)",
    ],
    "prepayment_charge": [
        rf"\b(?:prepayment\s+charge\s+amount|prepayment\s+charges?|part\s+payment\s+charges?)\b\s*[:\-]?\s*(?:INR|Rs\.?|₹)\s*{NUMBER}(?!\s*%)",
    ],
    "prepayment_charge_percentage": [
        rf"\b(?:prepayment\s+charges?|part\s+payment\s+charges?)\b\s*[:\-]?\s*{NUMBER}\s*(?:%|percent)(?!\w)",
    ],
    "penal_charge": [
        rf"\b(?:penal\s+charge\s+amount|penal\s+charges?|penal\s+fee|additional\s+penal\s+charges?)\b\s*[:\-]?\s*(?:INR|Rs\.?|₹)\s*{NUMBER}(?!\s*%)",
    ],
    "penal_charge_percentage": [
        rf"\b(?:penal\s+charges?|additional\s+penal\s+charges?)\b\s*[:\-]?\s*{NUMBER}\s*(?:%|percent)(?!\w)",
    ],
    "late_payment_fee": [
        rf"\b(?:late\s+payment\s+fee\s+amount|late\s+payment\s+fee|late\s+payment\s+charges?|overdue\s+charges?)\b\s*[:\-]?\s*(?:INR|Rs\.?|₹)\s*{NUMBER}(?!\s*%)",
    ],
    "late_payment_fee_percentage": [
        rf"\b(?:late\s+payment\s+fee|late\s+payment\s+charges?|overdue\s+charges?)\b\s*[:\-]?\s*{NUMBER}\s*(?:%|percent)(?!\w)",
    ],
    "bounce_charge": [
        rf"\b(?:cheque\s+bounce\s+charges?|NACH\s+bounce\s+charges?|ECS\s+bounce\s+charges?|payment\s+bounce\s+charges?|dishonour\s+charges?)\b\s*[:\-]?\s*(?:INR|Rs\.?|₹)?\s*{NUMBER}",
    ],
}

INTEREST_TYPE_PATTERNS = {
    "fixed": [
        r"\bfixed\s+(?:rate|interest\s+rate)\b",
        r"\binterest\s+rate\s+type\s*[:\-]?\s*fixed\b",
    ],
    "floating": [
        r"\bfloating\s+(?:rate|interest\s+rate)\b",
        r"\bvariable\s+(?:rate|interest\s+rate)\b",
        r"\binterest\s+rate\s+type\s*[:\-]?\s*(?:floating|variable)\b",
    ],
}


def _find_field_on_pages(pages, patterns, field):
    for page in pages:
        page_text = page.get("text", "") or ""
        for pattern in patterns:
            match = re.search(pattern, page_text, re.IGNORECASE)
            if not match:
                continue
            raw_value = match.group(1).replace(",", "").strip()
            try:
                value = Decimal(raw_value)
                if field == "tenure_months":
                    unit = match.group(2).lower()
                    if unit.startswith(("year", "yr")):
                        value *= Decimal("12")
                    if value != value.to_integral_value():
                        continue
                    value = int(value)
                return value, page.get("page")
            except (InvalidOperation, ValueError, IndexError):
                continue
    return None, None


def _find_interest_type(pages):
    for page in pages:
        page_text = page.get("text", "") or ""
        for interest_type, patterns in INTEREST_TYPE_PATTERNS.items():
            if any(re.search(pattern, page_text, re.IGNORECASE) for pattern in patterns):
                return interest_type, page.get("page")
    return None, None


def extract_loan_details(pages):
    """
    Extract supported personal-loan fields from selectable PDF text.

    This is deterministic, label-led regex extraction. It is not OCR,
    generative AI, legal interpretation, or proof that a document is genuine.
    Returned values retain the existing '<field>_page' convention.
    """
    if not isinstance(pages, (list, tuple)):
        raise TypeError("pages must be a list of page dictionaries.")

    details = {}
    for field, patterns in FIELD_PATTERNS.items():
        value, page_number = _find_field_on_pages(pages, patterns, field)
        if value is not None:
            details[field] = value
            details[f"{field}_page"] = page_number

    interest_type, interest_type_page = _find_interest_type(pages)
    if interest_type is not None:
        details["interest_type"] = interest_type
        details["interest_type_page"] = interest_type_page

    # Derive a fee amount only when the PDF states a percentage and principal.
    if (
        details.get("processing_fee") is None
        and details.get("processing_fee_percentage") is not None
        and details.get("loan_amount") is not None
    ):
        details["processing_fee"] = (
            details["loan_amount"] * details["processing_fee_percentage"] / Decimal("100")
        )
        details["processing_fee_page"] = details.get("processing_fee_percentage_page")
        details["processing_fee_calculated"] = True

    return details
