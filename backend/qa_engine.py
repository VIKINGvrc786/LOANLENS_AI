"""Multilingual rule-based Q&A assistant for LoanLens AI.

Allows borrowers to ask questions in English or Indian regional languages
and receive simple, farmer-friendly answers grounded in their exact,
unaltered loan figures.
"""

from __future__ import annotations

from backend.explanation_engine import format_value, get_localized_field_label, safe_decimal
from backend.i18n import DEFAULT_LANGUAGE, normalize_regional_digits, t

# Multilingual keyword groups covering English, transliterated terms, and all
# 11 regional Indian scripts supported by LoanLens AI.
INTENT_KEYWORDS: list[tuple[str, tuple[str, ...]]] = [
    (
        "apr",
        (
            "apr", "annual percentage", "true cost", "effective rate",
            "एपीआर", "कुल सालाना खर्च", "असली सालाना खर्च",
            "एकूण वार्षिक खर्च", "કુલ વાર્ષિક ખર્ચ", "প্রকৃত বার্ষিক খরচ",
            "உண்மையான ஆண்டு செலவு", "నిజమైన వార్షిక ఖర్చు",
            "ನಿಜವಾದ ವಾರ್ಷಿಕ ವೆಚ್ಚ", "യഥാർത്ഥ വാർഷിക ചെലവ്",
            "ਅਸਲ ਸਾਲਾਨਾ ਖਰਚ", "ପ୍ରକୃତ ବାର୍ଷିକ ଖର୍ଚ୍ଚ", "প্ৰকৃত বাৰ্ষিক খৰচ",
        ),
    ),
    (
        "mismatch",
        (
            "mismatch", "differ", "difference", "match", "compare", "kfs", "agreement",
            "same", "conflict", "discrepancy",
            "अंतर", "मेल", "तुलना", "समझौता", "फ़र्क", "फर्क",
            "तफावत", "जुळतात", "करार", "મેળ", "તફાવત", "અમিল",
            "অমিল", "চুক্তি", "பொருந்து", "வேறுபாடு", "ஒப்பந்தம்",
            "తేడా", "సరిపో", "ఒప్పందం", "ಹೊಂದಾಣಿಕೆ", "ವ್ಯತ್ಯಾಸ", "ಒಪ್ಪಂದ",
            "യോജിക്കുന്നു", "വ്യത്യാസം", "കരാർ", "ਮੇਲ", "ਫ਼ਰਕ", "ਸਮਝੌਤਾ",
            "ପାର୍ଥକ୍ୟ", "ମିଳୁ", "ଚୁକ୍ତି", "অমিল", "মিল", "চুক্তি",
        ),
    ),
    (
        "disbursed",
        (
            "disburs", "in hand", "credited", "less money", "net amount", "bank account",
            "कम क्यों", "हाथ में", "खाते में", "कटौती", "कमी",
            "हातात", "खात्यात", "ओછા કેમ", "ખાતામાં", "হাতে পাওয়া", "কম কেন",
            "கையில்", "குறைவாக", "చేతికి", "తక్కువగా", "ಕೈಗೆ", "ಕಡಿಮೆ",
            "കയ്യിൽ", "കുറവ്", "ਹੱਥ ਵਿੱਚ", "ਘੱਟ", "ହାତକୁ", "କମ୍",
            "হাতত", "কম কিয়",
        ),
    ),
    (
        "early",
        (
            "foreclos", "prepay", "pre-pay", "close early", "early closure",
            "pay off early", "part payment", "lump sum",
            "पहले बंद", "समय से पहले", "अग्रिम", "फोरक्लोज",
            "मुदतीपूर्वी", "लवकर बंद", "આગાઉ", "વહેલી", "সময়ের আগে", "আগে বন্ধ",
            "முன்கூட்டியே", "அடைக்க", "ముందుగా", "మూసివే", "ಅವಧಿಗೂ ಮುನ್ನ", "ಬೇಗ ಮುಚ್ಚ",
            "നേരത്തെ", "അടച്ചുതീർ", "ਸਮੇਂ ਤੋਂ ਪਹਿਲਾਂ", "ਜਲਦੀ ਬੰਦ",
            "ଅବଧି ପୂର୍ବରୁ", "ଶୀଘ୍ର ବନ୍ଦ", "আগতীয়াকৈ", "সময়ৰ আগতে",
        ),
    ),
    (
        "late",
        (
            "late", "penal", "penalty", "bounce", "nach", "ecs", "cheque",
            "miss", "delay", "overdue", "default", "fine",
            "देरी", "जुर्माना", "बाउंस", "चूक", "दंड", "खाता खाली",
            "उशिरा", "दंड", "थकीत", "મોડા", "બાઉન્સ", "દંડ",
            "দেরি", "জরিমানা", "বাউন্স", "தாமத", "அபராத", "திரும்பல்",
            "ఆలస్య", "జరిమానా", "బౌన్స్", "ತಡ", "ದಂಡ", "ಬೌನ್ಸ್",
            "വൈകി", "പിഴ", "ബൗൺസ്", "ਦੇਰੀ", "ਜੁਰਮਾਨਾ", "ਬਾਊਂਸ",
            "ବିଳମ୍ବ", "ଜରିମାନା", "ବାଉନ୍ସ", "পলম", "জৰিমনা", "বাউন্স",
        ),
    ),
    (
        "emi",
        (
            "emi", "installment", "instalment", "monthly payment", "per month",
            "repayment", "total pay", "how much pay",
            "किस्त", "मासिक", "ईएमआई", "कुल भुगतान", "हप्ता",
            "मासिक हप्ता", "हप्तो", "માસિક", "કિસ્તી", "কিস্তি", "মাসিক",
            "மாதத் தவணை", "தவணை", "వాయిదా", "నెలవారీ", "ಕಂತು", "ಮಾಸಿಕ",
            "തവണ", "പ്രതിമാസ", "ਕਿਸ਼ਤ", "ਮਹੀਨਾਵਾਰ", "କିସ୍ତି", "ମାସିକ",
            "কিস্তি", "মাহেকীয়া",
        ),
    ),
    (
        "fees",
        (
            "fee", "charge", "processing", "insurance", "stamp", "documentation",
            "hidden", "cost",
            "फीस", "शुल्क", "प्रोसेसिंग", "बीमा", "स्टाम्प",
            "फी", "विमा", "ફી", "વીમા", "પ્રોસેસિંગ", "ফি", "বীমা", "চার্জ",
            "கட்டணம்", "காப்பீடு", "ఫీజు", "బీమా", "ಶುಲ್ಕ", "ವಿಮೆ",
            "ഫീസ്", "ഇൻഷുറൻസ്", "ਫੀਸ", "ਬੀਮਾ", "ଫି", "ବୀମା", "ଶୁଳ୍କ",
            "মাচুল", "বীমা",
        ),
    ),
    (
        "tenure",
        (
            "tenure", "duration", "months", "years", "period", "how long",
            "अवधि", "महीने", "साल", "कालावधी", "સમયગાળો", "মেয়াদ",
            "காலம்", "மாதங்கள்", "కాలపరిమితి", "నెలలు", "ಅವಧಿ", "ತಿಂಗಳು",
            "കാലാവധി", "മാസം", "ਮਿਆਦ", "ਮਹੀਨੇ", "ଅବଧି", "ମାସ",
            "ম্যাদ", "মাহ",
        ),
    ),
    (
        "interest",
        (
            "interest", "rate", "fixed", "floating", "reducing",
            "ब्याज", "दर", "व्याज", "વ્યાજ", "সুদ", "হার",
            "வட்டி", "వడ్డీ", "ಬಡ್ಡಿ", "ದರ", "പലിശ", "നിരക്ക്",
            "ਵਿਆਜ", "ਦਰ", "ସୁଧ", "ହାର", "সুত", "হাৰ",
        ),
    ),
]


def detect_question_intent(question: str) -> str:
    """Identify the primary loan topic from a user question."""
    if not question or not isinstance(question, str):
        return "fallback"

    normalized = normalize_regional_digits(question).strip().casefold()
    if not normalized:
        return "fallback"

    for intent, keywords in INTENT_KEYWORDS:
        if any(keyword in normalized for keyword in keywords):
            return intent
    return "fallback"


def _fmt_field(details: dict, key: str, value_type: str, lang: str) -> str:
    value = details.get(key) if details else None
    return format_value(value, value_type, lang=lang)


def answer_loan_question(
    question: str,
    lang: str = DEFAULT_LANGUAGE,
    kfs: dict | None = None,
    agreement: dict | None = None,
    findings: list[dict] | None = None,
    scenario: dict | None = None,
) -> dict[str, object]:
    """Answer a borrower's question in ``lang`` using exact extracted/calculated values."""
    kfs = kfs or {}
    agreement = agreement or {}
    findings = findings or []
    scenario = scenario or {}

    intent = detect_question_intent(question)
    has_calc = scenario.get("emi") is not None
    has_docs = bool(kfs or agreement)

    if intent == "emi":
        if has_calc:
            emi = safe_decimal(scenario.get("emi"))
            principal = safe_decimal(scenario.get("principal"))
            rate = safe_decimal(scenario.get("annual_rate"))
            tenure = scenario.get("tenure_months")
            total_repayment = safe_decimal(scenario.get("total_repayment"))
            total_interest = safe_decimal(scenario.get("total_interest"))
            answer = t(
                "qa.ans_emi_with_values",
                lang=lang,
                emi=f"₹{emi:,.2f}" if emi is not None else t("ui.not_available", lang=lang),
                principal=f"₹{principal:,.2f}" if principal is not None else t("ui.not_available", lang=lang),
                rate=f"{rate}" if rate is not None else t("ui.not_available", lang=lang),
                tenure=tenure if tenure is not None else t("ui.not_available", lang=lang),
                total_repayment=f"₹{total_repayment:,.2f}" if total_repayment is not None else t("ui.not_available", lang=lang),
                total_interest=f"₹{total_interest:,.2f}" if total_interest is not None else t("ui.not_available", lang=lang),
            )
        else:
            answer = t("qa.ans_emi_general", lang=lang)

    elif intent == "apr":
        if kfs.get("apr") is not None or kfs.get("interest_rate") is not None:
            rate_val = kfs.get("interest_rate") or scenario.get("annual_rate")
            apr_val = kfs.get("apr") or agreement.get("apr")
            answer = t(
                "qa.ans_apr_with_values",
                lang=lang,
                rate=str(rate_val) if rate_val is not None else t("ui.not_available", lang=lang),
                apr=str(apr_val) if apr_val is not None else t("ui.not_available", lang=lang),
            )
        else:
            answer = t("qa.ans_apr_general", lang=lang)

    elif intent == "interest":
        rate_val = kfs.get("interest_rate") or scenario.get("annual_rate")
        if rate_val is not None:
            itype = kfs.get("interest_type") or agreement.get("interest_type")
            itype_str = format_value(itype, "category", lang=lang)
            total_interest = safe_decimal(scenario.get("total_interest"))
            answer = t(
                "qa.ans_interest_with_values",
                lang=lang,
                rate=str(rate_val),
                interest_type=itype_str,
                total_interest=f"₹{total_interest:,.2f}" if total_interest is not None else t("ui.not_available", lang=lang),
            )
        else:
            answer = t("qa.ans_interest_general", lang=lang)

    elif intent == "disbursed":
        if kfs.get("loan_amount") is not None or kfs.get("net_disbursed_amount") is not None:
            answer = t(
                "qa.ans_disbursed_with_values",
                lang=lang,
                loan_amount=_fmt_field(kfs, "loan_amount", "currency", lang),
                net_disbursed=_fmt_field(kfs, "net_disbursed_amount", "currency", lang),
                processing_fee=_fmt_field(kfs, "processing_fee", "currency", lang),
            )
        else:
            answer = t("qa.ans_disbursed_general", lang=lang)

    elif intent == "fees":
        merged = {**agreement, **kfs}
        fee_keys = ("processing_fee", "processing_fee_percentage", "insurance_premium", "stamp_duty", "documentation_fee")
        if any(merged.get(k) is not None for k in fee_keys):
            answer = t(
                "qa.ans_fees_with_values",
                lang=lang,
                processing_fee=_fmt_field(merged, "processing_fee", "currency", lang),
                processing_fee_pct=str(merged.get("processing_fee_percentage") if merged.get("processing_fee_percentage") is not None else t("ui.not_available", lang=lang)),
                insurance=_fmt_field(merged, "insurance_premium", "currency", lang),
                stamp_duty=_fmt_field(merged, "stamp_duty", "currency", lang),
                doc_fee=_fmt_field(merged, "documentation_fee", "currency", lang),
            )
        else:
            answer = t("qa.ans_fees_general", lang=lang)

    elif intent == "early":
        merged = {**agreement, **kfs}
        early_keys = ("foreclosure_charge", "foreclosure_charge_percentage", "prepayment_charge", "prepayment_charge_percentage")
        if any(merged.get(k) is not None for k in early_keys):
            answer = t(
                "qa.ans_early_with_values",
                lang=lang,
                foreclosure=_fmt_field(merged, "foreclosure_charge", "currency", lang),
                foreclosure_pct=str(merged.get("foreclosure_charge_percentage") if merged.get("foreclosure_charge_percentage") is not None else t("ui.not_available", lang=lang)),
                prepayment=_fmt_field(merged, "prepayment_charge", "currency", lang),
                prepayment_pct=str(merged.get("prepayment_charge_percentage") if merged.get("prepayment_charge_percentage") is not None else t("ui.not_available", lang=lang)),
            )
        else:
            answer = t("qa.ans_early_general", lang=lang)

    elif intent == "late":
        merged = {**agreement, **kfs}
        late_keys = ("late_payment_fee", "late_payment_fee_percentage", "penal_charge", "penal_charge_percentage", "bounce_charge")
        if any(merged.get(k) is not None for k in late_keys):
            answer = t(
                "qa.ans_late_with_values",
                lang=lang,
                late_fee=_fmt_field(merged, "late_payment_fee", "currency", lang),
                late_fee_pct=str(merged.get("late_payment_fee_percentage") if merged.get("late_payment_fee_percentage") is not None else t("ui.not_available", lang=lang)),
                penal=_fmt_field(merged, "penal_charge", "currency", lang),
                penal_pct=str(merged.get("penal_charge_percentage") if merged.get("penal_charge_percentage") is not None else t("ui.not_available", lang=lang)),
                bounce=_fmt_field(merged, "bounce_charge", "currency", lang),
            )
        else:
            answer = t("qa.ans_late_general", lang=lang)

    elif intent == "mismatch":
        if findings:
            matches = sum(1 for f in findings if f.get("status") == "MATCH")
            mismatches = [f for f in findings if f.get("status") == "POTENTIAL_MISMATCH"]
            incomplete = sum(1 for f in findings if f.get("status") == "INCOMPLETE")
            mismatch_names = ", ".join(get_localized_field_label(f, lang=lang) for f in mismatches)
            mismatch_list = f"({mismatch_names}) " if mismatch_names else ""
            answer = t(
                "qa.ans_mismatch_with_values",
                lang=lang,
                total=len(findings),
                matches=matches,
                mismatches=len(mismatches),
                incomplete=incomplete,
                mismatch_list=mismatch_list,
            )
        else:
            answer = t("qa.ans_mismatch_general", lang=lang)

    elif intent == "tenure":
        tenure = scenario.get("tenure_months") or kfs.get("tenure_months")
        if tenure is not None:
            answer = t("qa.ans_tenure_with_values", lang=lang, tenure=tenure)
        else:
            answer = t("qa.ans_tenure_general", lang=lang)

    else:
        answer = t("qa.ans_fallback", lang=lang)

    return {
        "intent": intent,
        "answer": answer,
        "has_loan_context": bool(has_calc or has_docs),
    }
