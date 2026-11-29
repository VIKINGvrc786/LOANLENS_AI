
import re
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


# ---------------------------------------------------------------------
# Extraction helpers
# ---------------------------------------------------------------------

NUMBER = r"(\d[\d,]*(?:\.\d+)?)"
CURRENCY = r"(?:Rs\.?|INR|₹)?\s*"

FIELD_PATTERNS = {
    "loan_amount": [
        rf"\b(?:loan amount|amount of loan|sanctioned loan amount|principal amount)\b\s*[:\-]?\s*{CURRENCY}{NUMBER}"
    ],
    "interest_rate": [
        rf"\b(?:annual interest rate|rate of interest|interest rate)\b\s*[:\-]?\s*{NUMBER}\s*(?:%|percent|per annum|p\.a\.)"
    ],
    "apr": [
        rf"\b(?:annual percentage rate|APR)\b\s*[:\-]?\s*{NUMBER}\s*(?:%|percent)?"
    ],
    "tenure_months": [
        r"\b(?:loan tenure|repayment tenure|tenure)\b\s*[:\-]?\s*(\d+)\s*months?\b",
        r"\b(\d+)\s*months?\s*(?:loan tenure|tenure)\b",
    ],
    "processing_fee_percentage": [
        rf"\bprocessing fee\b\s*[:\-]?\s*{NUMBER}\s*(?:%|percent)"
    ],
        "processing_fee": [
        rf"\bprocessing fee amount\b\s*[:\-]?\s*{CURRENCY}{NUMBER}",
        rf"\bprocessing fee\b\s*[:\-]?\s*(?:Rs\.?|INR|₹)\s*{NUMBER}",
    ],
    "documentation_fee": [
        rf"\b(?:documentation fee|document charges|documentation charges)\b\s*[:\-]?\s*{CURRENCY}{NUMBER}"
    ],
    "stamp_duty": [
        rf"\b(?:stamp duty|stamp charges|stamp fee)\b\s*[:\-]?\s*{CURRENCY}{NUMBER}"
    ],
    "insurance_premium": [
        rf"\b(?:insurance premium|loan insurance|insurance charges)\b\s*[:\-]?\s*{CURRENCY}{NUMBER}"
    ],
    "foreclosure_charge": [
        rf"\b(?:foreclosure charges?|foreclosure fee)\b\s*[:\-]?\s*{CURRENCY}{NUMBER}"
    ],
    "prepayment_charge": [
        rf"\b(?:prepayment charges?|prepayment fee|part[- ]payment charges?)\b\s*[:\-]?\s*{CURRENCY}{NUMBER}"
    ],
    "late_payment_fee": [
        rf"\b(?:late payment fee|late payment charges?|late fee)\b\s*[:\-]?\s*{CURRENCY}{NUMBER}"
    ],
    "bounce_charge": [
        rf"\b(?:cheque bounce charges?|bounce charges?|NACH return charges?|ECS return charges?)\b\s*[:\-]?\s*{CURRENCY}{NUMBER}"
    ],
    "penal_charge": [
        rf"\b(?:penal charges?|penalty charges?|penal fee)\b\s*[:\-]?\s*{CURRENCY}{NUMBER}"
    ],
}

FIELD_LABELS = {
    "loan_amount": "Loan amount",
    "interest_rate": "Annual interest rate",
    "apr": "Annual Percentage Rate (APR)",
    "tenure_months": "Loan tenure",
    "processing_fee_percentage": "Processing fee percentage",
    "processing_fee": "Processing fee",
    "documentation_fee": "Documentation fee",
    "stamp_duty": "Stamp duty",
    "insurance_premium": "Insurance premium",
    "foreclosure_charge": "Foreclosure charge",
    "prepayment_charge": "Prepayment charge",
    "late_payment_fee": "Late payment fee",
    "bounce_charge": "Cheque/NACH bounce charge",
    "penal_charge": "Penal charge",
}

# Only monetary amounts are compared by the existing app.
# The app formats every mismatch difference as rupees.
COMPARABLE_MONEY_FIELDS = {
    "loan_amount",
    "processing_fee",
    "documentation_fee",
    "stamp_duty",
    "insurance_premium",
    "foreclosure_charge",
    "prepayment_charge",
    "late_payment_fee",
    "bounce_charge",
    "penal_charge",
}


def _normalise_pages(pages):
    """Validate and normalise page records without changing source data."""
    normalised = []

    for index, page in enumerate(pages or [], start=1):
        if not isinstance(page, dict):
            continue

        text = page.get("text", "")
        if not isinstance(text, str):
            text = ""

        page_number = page.get("page", index)

        normalised.append({
            "page": page_number,
            "text": text
        })

    return normalised


def _to_decimal(raw_value):
    """Convert a captured numeric string into Decimal safely."""
    try:
        cleaned = str(raw_value).replace(",", "").strip()
        value = Decimal(cleaned)

        if not value.is_finite() or value < 0:
            return None

        return value

    except (InvalidOperation, ValueError, TypeError):
        return None


def _find_matches(text, patterns):
    """Return every valid match for a field's patterns."""
    matches = []

    for pattern in patterns:
        for match in re.finditer(pattern, text, re.IGNORECASE):
            value = _to_decimal(match.group(1))

            if value is not None:
                matches.append({
                    "value": value,
                    "start": match.start(),
                    "end": match.end()
                })

    # Remove duplicate matches caused by overlapping patterns.
    unique = []
    seen = set()

    for item in matches:
        signature = (item["value"], item["start"], item["end"])
        if signature not in seen:
            seen.add(signature)
            unique.append(item)

    return sorted(unique, key=lambda item: item["start"])


def _find_field(pages, field):
    """Find a field and retain the page containing the matched text."""
    patterns = FIELD_PATTERNS[field]
    matches = []

    for page in pages:
        for item in _find_matches(page["text"], patterns):
            matches.append({
                "value": item["value"],
                "page": page["page"],
                "position": item["start"]
            })

    if not matches:
        return None, None, 0

    # Use the first occurrence as the primary candidate.
    # Multiple occurrences are reported by the quality assessment.
    first = matches[0]

    return first["value"], first["page"], len(matches)


def extract_loan_details(pages):
    """
    Extract supported personal-loan terms from selectable PDF text.

    Returns Decimal/int values and their source page numbers.
    This is deterministic, rule-based extraction, not an AI model.

    APR is extracted only when explicitly stated in the document.
    No APR is inferred from the nominal interest rate.
    """

    pages = _normalise_pages(pages)
    details = {}
    occurrence_counts = {}

    for field in FIELD_PATTERNS:
        value, page, count = _find_field(pages, field)

        if value is not None:
            if field == "tenure_months":
                details[field] = int(value)
            else:
                details[field] = value

            details[f"{field}_page"] = page

        occurrence_counts[field] = count

    # Prefer an explicitly stated processing-fee amount.
    # If only a percentage and loan amount exist, calculate an estimate.
    # This estimate is not represented as a separately stated lender fee.
    if "processing_fee" not in details:
        if (
            "processing_fee_percentage" in details
            and "loan_amount" in details
        ):
            estimated_fee = (
                details["loan_amount"]
                * details["processing_fee_percentage"]
                / Decimal("100")
            ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

            details["processing_fee"] = estimated_fee
            details["processing_fee_page"] = details.get(
                "processing_fee_percentage_page"
            )
            details["processing_fee_is_estimate"] = True
        else:
            details["processing_fee_is_estimate"] = False
    else:
        details["processing_fee_is_estimate"] = False

    # Keep extraction metadata separate from the financial values.
    details["_extraction_metadata"] = {
        "occurrence_counts": occurrence_counts,
        "pages_processed": len(pages),
        "text_characters": sum(len(p["text"]) for p in pages),
        "method": "rule_based_text_extraction",
    }

    return details


def assess_extraction_quality(details):
    """
    Return confidence indicators and missing-field warnings.

    Confidence is a heuristic indicator, not a statistical probability
    that the extracted value is correct.
    """

    details = details or {}
    metadata = details.get("_extraction_metadata", {})
    counts = metadata.get("occurrence_counts", {})

    core_fields = [
        "loan_amount",
        "interest_rate",
        "tenure_months",
    ]

    optional_fields = [
        "apr",
        "processing_fee",
        "documentation_fee",
        "stamp_duty",
        "insurance_premium",
        "foreclosure_charge",
        "prepayment_charge",
        "late_payment_fee",
        "bounce_charge",
        "penal_charge",
    ]

    extracted_core = sum(
        details.get(field) is not None for field in core_fields
    )

    confidence = round(
        (extracted_core / len(core_fields)) * 100
    )

    warnings = []

    for field in core_fields:
        if details.get(field) is None:
            warnings.append(
                f"Important field not extracted: {FIELD_LABELS[field]}."
            )

    for field in optional_fields:
        if details.get(field) is None:
            warnings.append(
                f"Not found in selectable text: {FIELD_LABELS[field]}. "
                "Check the original document manually."
            )

    ambiguous_fields = []

    for field, count in counts.items():
        if count > 1:
            ambiguous_fields.append(field)
            warnings.append(
                f"Multiple possible values found for "
                f"{FIELD_LABELS.get(field, field)}. "
                "Manual confirmation is recommended."
            )

    if details.get("processing_fee_is_estimate"):
        warnings.append(
            "Processing fee was estimated from the stated percentage "
            "and loan amount; it was not explicitly stated as an amount."
        )

    if details.get("apr") is None:
        warnings.append(
            "APR was not explicitly extracted. Do not treat the nominal "
            "interest rate as APR."
        )

    return {
        "core_field_coverage_percent": confidence,
        "confidence_label": (
            "Core fields present"
            if confidence == 100
            else "Partial extraction"
            if confidence > 0
            else "Insufficient extraction"
        ),
        "missing_core_fields": [
            FIELD_LABELS[field]
            for field in core_fields
            if details.get(field) is None
        ],
        "ambiguous_fields": ambiguous_fields,
        "warnings": warnings,
        "is_scanned_or_unreadable": (
            metadata.get("text_characters", 0) == 0
        ),
        "note": (
            "This is a rule-based coverage indicator, not a calibrated "
            "confidence probability. Always verify extracted values "
            "against the original document."
        ),
    }
