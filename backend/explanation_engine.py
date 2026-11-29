"""Offline, rule-based multilingual explanation engine for LoanLens AI."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation

from backend.i18n import DEFAULT_LANGUAGE, t


def safe_decimal(value):
    """Safely convert a value to Decimal without altering precision."""
    if value is None or isinstance(value, bool):
        return None

    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return None


def get_localized_field_label(item: dict, lang: str = DEFAULT_LANGUAGE) -> str:
    """Return the borrower-facing field label in ``lang``."""
    field_key = item.get("key")
    if field_key:
        translated = t(f"fields.{field_key}.label", lang=lang)
        if translated != f"fields.{field_key}.label":
            return translated
    return item.get("field") or t("ui.not_available", lang=lang)


def format_value(value, value_type, lang: str = DEFAULT_LANGUAGE):
    """Format values according to their financial type without altering numbers."""
    if value is None:
        return t("ui.not_available", lang=lang)

    if value_type == "category":
        raw = str(value).strip().lower()
        if raw == "fixed":
            return t("status.interest_type_fixed", lang=lang)
        if raw == "floating":
            return t("status.interest_type_floating", lang=lang)
        return str(value)

    number = safe_decimal(value)
    if number is None:
        return str(value)

    if value_type == "currency":
        return f"₹{number:,.2f}"

    if value_type == "percentage":
        return f"{number:,.2f}%"

    if value_type == "months":
        return t("ui.months_unit", lang=lang, value=int(number))

    return str(number)


def generate_explanations(
    kfs,
    agreement,
    findings,
    scenario=None,
    lang: str = DEFAULT_LANGUAGE,
):
    """Generate offline, rule-based, farmer-friendly explanations in ``lang``."""
    scenario = scenario or {}
    findings = findings or []

    emi = scenario.get("emi")
    total_repayment = scenario.get("total_repayment")
    total_interest = scenario.get("total_interest")

    matches = [item for item in findings if item.get("status") == "MATCH"]
    mismatches = [item for item in findings if item.get("status") == "POTENTIAL_MISMATCH"]
    incomplete = [item for item in findings if item.get("status") == "INCOMPLETE"]

    summary = [
        t("explanations.summary_compared", lang=lang, count=len(findings)),
        t("explanations.summary_matches", lang=lang, count=len(matches)),
    ]

    if mismatches:
        summary.append(
            t("explanations.summary_mismatches", lang=lang, count=len(mismatches))
        )

    if incomplete:
        summary.append(
            t("explanations.summary_incomplete", lang=lang, count=len(incomplete))
        )

    if not mismatches and not incomplete:
        summary.append(t("explanations.summary_all_match", lang=lang))

    lender_questions = []

    for item in mismatches:
        field_label = get_localized_field_label(item, lang=lang)
        value_type = item.get("value_type", "unknown")

        kfs_value = format_value(item.get("kfs_value"), value_type, lang=lang)
        agreement_value = format_value(
            item.get("agreement_value"), value_type, lang=lang
        )

        summary.append(
            t(
                "explanations.summary_mismatch_detail",
                lang=lang,
                field=field_label,
                kfs_value=kfs_value,
                agreement_value=agreement_value,
            )
        )

        lender_questions.append(
            t(
                "explanations.question_mismatch",
                lang=lang,
                field=field_label,
                kfs_value=kfs_value,
                agreement_value=agreement_value,
            )
        )

    for item in incomplete:
        field_label = get_localized_field_label(item, lang=lang)
        lender_questions.append(
            t("explanations.question_incomplete", lang=lang, field=field_label)
        )

    if emi is not None:
        emi_value = safe_decimal(emi)
        if emi_value is not None:
            summary.append(
                t("explanations.summary_emi", lang=lang, emi=f"₹{emi_value:,.2f}")
            )

    if total_repayment is not None:
        repayment_value = safe_decimal(total_repayment)
        if repayment_value is not None:
            summary.append(
                t(
                    "explanations.summary_total_repayment",
                    lang=lang,
                    total_repayment=f"₹{repayment_value:,.2f}",
                )
            )

    if total_interest is not None:
        interest_value = safe_decimal(total_interest)
        if interest_value is not None:
            summary.append(
                t(
                    "explanations.summary_total_interest",
                    lang=lang,
                    total_interest=f"₹{interest_value:,.2f}",
                )
            )

    if not lender_questions:
        lender_questions.append(t("explanations.question_default", lang=lang))

    overall_message = t("explanations.overall_message", lang=lang)

    return {
        "summary": summary,
        "overall_message": overall_message,
        "lender_questions": lender_questions,
    }
