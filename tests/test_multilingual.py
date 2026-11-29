"""Comprehensive tests for LoanLens AI multilingual support."""

from decimal import Decimal
import os
from pathlib import Path
import unittest

import pymupdf
from streamlit.testing.v1 import AppTest

from backend.explanation_engine import generate_explanations
from backend.financial_engine import calculate_emi, calculate_loan_totals
from backend.font_manager import find_indic_font_path, font_supports_text
from backend.i18n import (
    DEFAULT_LANGUAGE,
    LANGUAGE_CODES,
    get_missing_keys,
    normalize_language_code,
    normalize_regional_digits,
    parse_localized_number,
    t,
)
from backend.loan_extractor import extract_loan_details
from backend.pdf_processor import extract_text_from_pdf
from backend.qa_engine import answer_loan_question, detect_question_intent
from backend.report_generator import (
    generate_clarity_report,
    generate_clarity_report_pdf,
)
from backend.verification import compare_loan_documents

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class I18nArchitectureTests(unittest.TestCase):
    def test_default_language_is_english(self):
        self.assertEqual(DEFAULT_LANGUAGE, "en")
        self.assertIn("en", LANGUAGE_CODES)

    def test_required_indian_languages_are_supported(self):
        expected = {"en", "hi", "mr", "gu", "bn", "ta", "te", "kn", "ml", "pa", "or", "as"}
        self.assertTrue(expected.issubset(set(LANGUAGE_CODES)))

    def test_all_locale_files_have_full_key_parity_with_english(self):
        for code in LANGUAGE_CODES:
            missing = get_missing_keys(code)
            self.assertEqual(
                missing,
                set(),
                f"Locale '{code}' is missing keys: {sorted(missing)}",
            )

    def test_fallback_to_english_for_unknown_language_or_key(self):
        self.assertEqual(normalize_language_code("xx"), "en")
        self.assertEqual(normalize_language_code("hi-IN"), "hi")
        self.assertEqual(t("ui.section_upload_header", lang="xx"), t("ui.section_upload_header", lang="en"))
        self.assertEqual(t("nonexistent.translation.key", lang="hi"), "nonexistent.translation.key")

    def test_regional_digit_normalization_and_number_parsing(self):
        self.assertEqual(normalize_regional_digits("२५००००"), "250000")
        self.assertEqual(parse_localized_number("₹२,५०,०००.५०"), Decimal("250000.50"))
        self.assertEqual(parse_localized_number("૫૦૦૦૦"), Decimal("50000"))
        self.assertEqual(parse_localized_number("৯.২৫%"), Decimal("9.25"))
        self.assertIsNone(parse_localized_number("not a number"))


class FinancialAndExtractionIntegrityTests(unittest.TestCase):
    def test_sample_pdf_extraction_and_verification_unchanged(self):
        kfs_path = PROJECT_ROOT / "sample_documents" / "test_kfs.pdf"
        agr_path = PROJECT_ROOT / "sample_documents" / "test_agreement.pdf"
        with kfs_path.open("rb") as f:
            kfs_pages = extract_text_from_pdf(f)
        with agr_path.open("rb") as f:
            agr_pages = extract_text_from_pdf(f)

        kfs = extract_loan_details(kfs_pages)
        agr = extract_loan_details(agr_pages)

        self.assertEqual(kfs["loan_amount"], Decimal("2500000"))
        self.assertEqual(kfs["interest_rate"], Decimal("9.25"))
        self.assertEqual(kfs["tenure_months"], 120)
        self.assertEqual(kfs["processing_fee"], Decimal("50000"))
        self.assertEqual(agr["processing_fee"], Decimal("75000"))

        findings = compare_loan_documents(kfs, agr)
        fee_finding = next(item for item in findings if item["key"] == "processing_fee")
        self.assertEqual(fee_finding["status"], "POTENTIAL_MISMATCH")
        self.assertEqual(fee_finding["difference"], Decimal("25000"))

    def test_explanations_preserve_numerical_values_across_languages(self):
        kfs = {
            "loan_amount": Decimal("500000"),
            "interest_rate": Decimal("12"),
            "tenure_months": 48,
            "processing_fee": Decimal("5000"),
        }
        agr = {
            "loan_amount": Decimal("500000"),
            "interest_rate": Decimal("12"),
            "tenure_months": 48,
            "processing_fee": Decimal("7500"),
        }
        findings = compare_loan_documents(kfs, agr)
        totals = calculate_loan_totals(500000, 12, 48)
        scenario = {
            "principal": Decimal("500000"),
            "annual_rate": Decimal("12"),
            "tenure_months": 48,
            "emi": totals["emi"],
            "total_repayment": totals["total_repayment"],
            "total_interest": totals["total_interest"],
        }

        expected_emi = f"₹{totals['emi']:,.2f}"
        for code in LANGUAGE_CODES:
            exp = generate_explanations(kfs, agr, findings, scenario, lang=code)
            joined = "\n".join(exp["summary"] + exp["lender_questions"])
            self.assertIn(expected_emi, joined, f"Missing EMI in {code}")
            self.assertIn("₹5,000.00", joined, f"Missing KFS fee in {code}")
            self.assertIn("₹7,500.00", joined, f"Missing Agreement fee in {code}")


class MultilingualQATests(unittest.TestCase):
    def test_regional_questions_route_and_quote_exact_numbers(self):
        kfs = {
            "loan_amount": Decimal("200000"),
            "net_disbursed_amount": Decimal("196000"),
            "interest_rate": Decimal("10"),
            "apr": Decimal("11.4"),
            "processing_fee": Decimal("4000"),
        }
        scenario = {
            "principal": Decimal("200000"),
            "annual_rate": Decimal("10"),
            "tenure_months": 24,
            "emi": calculate_emi(200000, 10, 24),
            "total_repayment": Decimal("221495.68"),
            "total_interest": Decimal("21495.68"),
        }
        samples = [
            ("hi", "मेरी मासिक किस्त (EMI) कितनी है?", "emi", "₹"),
            ("mr", "APR म्हणजे काय?", "apr", "11.4%"),
            ("ta", "கையில் வரும் பணம் குறைவாக இருப்பது ஏன்?", "disbursed", "196,000.00"),
            ("bn", "সময়ের আগে ঋণ বন্ধ করলে কি চার্জ লাগবে?", "early", "Foreclosure"),
        ]
        for lang, question, expected_intent, expected_fragment in samples:
            self.assertEqual(detect_question_intent(question), expected_intent)
            res = answer_loan_question(
                question,
                lang=lang,
                kfs=kfs,
                scenario=scenario,
            )
            self.assertEqual(res["intent"], expected_intent)
            self.assertIn(expected_fragment, res["answer"])


class RegionalFontAndPDFTests(unittest.TestCase):
    def test_indic_font_supports_all_regional_samples(self):
        font_path = find_indic_font_path()
        self.assertIsNotNone(font_path, "Expected an Indic-capable font on the system")
        samples = {
            "hi": "नमस्ते किसान ₹5,00,000",
            "mr": "कर्ज तपशील व व्याजदर",
            "gu": "લોન અને વ્યાજ દર",
            "bn": "ঋণ ও সুদের হার",
            "ta": "கடன் மற்றும் வட்டி விகிதம்",
            "te": "రుణం మరియు వడ్డీ రేటు",
            "kn": "ಸಾಲ ಮತ್ತು ಬಡ್ಡಿ ದರ",
            "ml": "വായ്പയും പലിശ നിരക്കും",
            "pa": "ਕਰਜ਼ਾ ਅਤੇ ਵਿਆਜ ਦਰ",
            "or": "ଋଣ ଏବଂ ସୁଧ ହାର",
            "as": "ঋণ আৰু সুতৰ হাৰ",
        }
        for code, text in samples.items():
            self.assertTrue(
                font_supports_text(font_path, text),
                f"Font {font_path} missing glyphs for '{code}'",
            )

    def test_generate_pdf_and_markdown_reports_for_all_languages(self):
        kfs = {
            "loan_amount": Decimal("500000"),
            "interest_rate": Decimal("12"),
            "tenure_months": 48,
            "processing_fee": Decimal("5000"),
            "loan_amount_page": 1,
            "processing_fee_page": 1,
        }
        agr = {
            "loan_amount": Decimal("500000"),
            "interest_rate": Decimal("12"),
            "tenure_months": 48,
            "processing_fee": Decimal("7500"),
            "loan_amount_page": 1,
            "processing_fee_page": 2,
        }
        findings = compare_loan_documents(kfs, agr)
        totals = calculate_loan_totals(500000, 12, 48)
        scenario = {
            "principal": Decimal("500000"),
            "annual_rate": Decimal("12"),
            "tenure_months": 48,
            "emi": totals["emi"],
            "total_repayment": totals["total_repayment"],
            "total_interest": totals["total_interest"],
        }

        for code in LANGUAGE_CODES:
            exp = generate_explanations(kfs, agr, findings, scenario, lang=code)
            note = t("ui.borrower_note_placeholder", lang=code)

            md = generate_clarity_report(
                kfs, agr, findings, totals["emi"], scenario, exp, lang=code, borrower_note=note
            )
            self.assertIn("500,000.00", md)
            self.assertIn("12%", md)

            pdf_bytes = generate_clarity_report_pdf(
                kfs, agr, findings, totals["emi"], scenario, exp, lang=code, borrower_note=note
            )
            self.assertTrue(pdf_bytes.startswith(b"%PDF-"), f"Invalid PDF header for {code}")
            with pymupdf.open(stream=pdf_bytes, filetype="pdf") as doc:
                self.assertGreaterEqual(len(doc), 1)
                pix = doc[0].get_pixmap(dpi=72)
                self.assertGreater(len(pix.samples), 0)


class StreamlitAppIntegrationTests(unittest.TestCase):
    def test_language_switching_and_manual_regional_flow(self):
        os.environ.setdefault("STREAMLIT_BROWSER_GATHER_USAGE_STATS", "false")
        at = AppTest.from_file(str(PROJECT_ROOT / "backend" / "app.py")).run()
        self.assertEqual(len(at.exception), 0)
        self.assertEqual(at.selectbox(key="language").value, "en")

        # Switch through every supported language and verify zero runtime errors
        for code in LANGUAGE_CODES:
            at.selectbox(key="language").set_value(code).run()
            self.assertEqual(len(at.exception), 0, f"AppTest failed for '{code}': {at.exception}")

        # Test Hindi manual calculator with Devanagari numerals + Q&A
        at.selectbox(key="language").set_value("hi").run()
        at.toggle(key="use_manual_calc").set_value(True).run()
        at.text_input(key="manual_principal_text").set_value("२५००००").run()
        at.text_input(key="manual_rate_text").set_value("९.२५").run()
        at.text_input(key="manual_tenure_text").set_value("१२०").run()
        self.assertEqual(len(at.exception), 0)

        metric_values = [m.value for m in at.metric]
        expected_emi = f"₹{calculate_emi(250000, Decimal('9.25'), 120):,.2f}"
        self.assertIn(expected_emi, metric_values)

        # Tap a Hindi quick-question button and verify an answer renders cleanly
        at.button(key="btn_quick_q_emi").click().run()
        self.assertEqual(len(at.exception), 0)
        success_texts = [s.value for s in at.success]
        self.assertTrue(any(expected_emi in txt for txt in success_texts))


if __name__ == "__main__":
    unittest.main()
