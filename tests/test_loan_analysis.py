import unittest
from decimal import Decimal

from backend.loan_extractor import extract_loan_details
from backend.verification import compare_loan_documents


class LoanLensV2ExtractionTests(unittest.TestCase):
    def test_extracts_core_terms_and_source_pages(self):
        pages = [
            {"page": 1, "text": "Sanctioned Loan Amount: Rs. 5,00,000\nAnnual Interest Rate: 12%"},
            {"page": 2, "text": "Loan Tenure: 4 years\nMonthly EMI: ₹13,166.67\nAPR: 13.2%"},
        ]
        result = extract_loan_details(pages)
        self.assertEqual(result["loan_amount"], Decimal("500000"))
        self.assertEqual(result["loan_amount_page"], 1)
        self.assertEqual(result["interest_rate"], Decimal("12"))
        self.assertEqual(result["interest_rate_page"], 1)
        self.assertEqual(result["tenure_months"], 48)
        self.assertEqual(result["tenure_months_page"], 2)
        self.assertEqual(result["emi"], Decimal("13166.67"))
        self.assertEqual(result["apr"], Decimal("13.2"))

    def test_extracts_fees_and_additional_charges(self):
        pages = [{"page": 3, "text": (
            "Processing Fee Amount: Rs. 7,500\nInsurance Premium: Rs. 2,000\n"
            "Stamp Duty: Rs. 500\nDocumentation Fee: Rs. 300\n"
            "Foreclosure Charges: 4%\nPrepayment Charges: 2%\n"
            "Penal Charges: Rs. 250\nLate Payment Fee: Rs. 500\n"
            "NACH Bounce Charges: Rs. 450"
        )}]
        result = extract_loan_details(pages)
        expected = {
            "processing_fee": Decimal("7500"),
            "insurance_premium": Decimal("2000"),
            "stamp_duty": Decimal("500"),
            "documentation_fee": Decimal("300"),
            "foreclosure_charge_percentage": Decimal("4"),
            "prepayment_charge_percentage": Decimal("2"),
            "penal_charge": Decimal("250"),
            "late_payment_fee": Decimal("500"),
            "bounce_charge": Decimal("450"),
        }
        for field, value in expected.items():
            self.assertEqual(result[field], value, field)
            self.assertEqual(result[f"{field}_page"], 3)

    def test_processing_fee_percentage_is_derived_when_amount_absent(self):
        result = extract_loan_details([{
            "page": 1, "text": "Loan Amount: ₹2,00,000\nProcessing Fee: 2%"
        }])
        self.assertEqual(result["processing_fee"], Decimal("4000"))
        self.assertTrue(result["processing_fee_calculated"])

    def test_explicit_processing_fee_wins_over_percentage(self):
        result = extract_loan_details([{
            "page": 1,
            "text": "Loan Amount: ₹2,00,000\nProcessing Fee: 2%\nProcessing Fee Amount: ₹3,000"
        }])
        self.assertEqual(result["processing_fee"], Decimal("3000"))
        self.assertNotIn("processing_fee_calculated", result)

    def test_apr_is_not_confused_with_interest_rate(self):
        result = extract_loan_details([{
            "page": 1,
            "text": "Annual Interest Rate: 10%\nAnnual Percentage Rate (APR): 12.5%"
        }])
        self.assertEqual(result["interest_rate"], Decimal("10"))
        self.assertEqual(result["apr"], Decimal("12.5"))

    def test_extracts_fixed_and_floating_rate_type(self):
        fixed = extract_loan_details([{"page": 1, "text": "Interest Rate Type: Fixed"}])
        floating = extract_loan_details([{"page": 2, "text": "Floating Interest Rate"}])
        self.assertEqual(fixed["interest_type"], "fixed")
        self.assertEqual(floating["interest_type"], "floating")

    def test_extracts_net_disbursed_amount(self):
        result = extract_loan_details([{
            "page": 2, "text": "Net Amount Disbursed: Rs. 4,92,500"
        }])
        self.assertEqual(result["net_disbursed_amount"], Decimal("492500"))
        self.assertEqual(result["net_disbursed_amount_page"], 2)

    def test_missing_fields_are_not_fabricated(self):
        result = extract_loan_details([{"page": 1, "text": "Welcome to your loan account."}])
        self.assertNotIn("loan_amount", result)
        self.assertNotIn("apr", result)
        self.assertNotIn("emi", result)

    def test_invalid_pages_argument_is_rejected(self):
        with self.assertRaises(TypeError):
            extract_loan_details("not pages")


class LoanLensV2VerificationTests(unittest.TestCase):
    def test_matching_values_preserve_source_pages(self):
        kfs = {"loan_amount": Decimal("500000"), "loan_amount_page": 1}
        agreement = {"loan_amount": Decimal("500000"), "loan_amount_page": 2}
        result = compare_loan_documents(kfs, agreement)
        item = next(x for x in result if x["key"] == "loan_amount")
        self.assertEqual(item["status"], "MATCH")
        self.assertEqual(item["kfs_page"], 1)
        self.assertEqual(item["agreement_page"], 2)

    def test_processing_fee_difference_is_potential_mismatch(self):
        kfs = {"processing_fee": Decimal("5000"), "processing_fee_page": 1}
        agreement = {"processing_fee": Decimal("7500"), "processing_fee_page": 4}
        result = compare_loan_documents(kfs, agreement)
        item = next(x for x in result if x["key"] == "processing_fee")
        self.assertEqual(item["status"], "POTENTIAL_MISMATCH")
        self.assertEqual(item["difference"], Decimal("2500"))

    def test_missing_value_is_incomplete(self):
        result = compare_loan_documents({"loan_amount": Decimal("500000")}, {})
        item = next(x for x in result if x["key"] == "loan_amount")
        self.assertEqual(item["status"], "INCOMPLETE")
        self.assertIsNone(item["difference"])

    def test_interest_rate_and_apr_are_separate_fields(self):
        kfs = {"interest_rate": Decimal("10"), "apr": Decimal("12")}
        agreement = {"interest_rate": Decimal("10"), "apr": Decimal("12")}
        result = compare_loan_documents(kfs, agreement)
        rate = next(x for x in result if x["key"] == "interest_rate")
        apr = next(x for x in result if x["key"] == "apr")
        self.assertEqual(rate["status"], "MATCH")
        self.assertEqual(apr["status"], "MATCH")

    def test_percentage_charges_are_compared_as_percentages(self):
        kfs = {"foreclosure_charge_percentage": Decimal("4")}
        agreement = {"foreclosure_charge_percentage": Decimal("5")}
        result = compare_loan_documents(kfs, agreement)
        item = next(x for x in result if x["key"] == "foreclosure_charge_percentage")
        self.assertEqual(item["status"], "POTENTIAL_MISMATCH")
        self.assertEqual(item["value_type"], "percentage")

    def test_interest_type_difference_is_detected(self):
        result = compare_loan_documents(
            {"interest_type": "fixed"},
            {"interest_type": "floating"}
        )
        item = next(x for x in result if x["key"] == "interest_type")
        self.assertEqual(item["status"], "POTENTIAL_MISMATCH")
        self.assertIsNone(item["difference"])

    def test_invalid_values_do_not_crash(self):
        result = compare_loan_documents(
            {"loan_amount": "not-a-number"},
            {"loan_amount": Decimal("500000")}
        )
        item = next(x for x in result if x["key"] == "loan_amount")
        self.assertEqual(item["status"], "INCOMPLETE")

    def test_wrong_input_types_are_rejected(self):
        with self.assertRaises(TypeError):
            compare_loan_documents([], {})


if __name__ == "__main__":
    unittest.main()
