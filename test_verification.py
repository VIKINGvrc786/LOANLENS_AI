
from backend.verification import compare_loan_documents


# Fictional KFS information
kfs = {
    "loan_amount": 2500000,
    "interest_rate": 9.25,
    "tenure_months": 120,
    "processing_fee": 50000
}

# Fictional loan agreement information
agreement = {
    "loan_amount": 2500000,
    "interest_rate": 9.25,
    "tenure_months": 120,
    "processing_fee": 75000
}


findings = compare_loan_documents(kfs, agreement)

print("\n===== LOANLENS AI VERIFICATION REPORT =====")

for finding in findings:
    print(f"\nField: {finding['field']}")
    print(f"Status: {finding['status']}")
    print(f"KFS value: {finding['kfs_value']}")
    print(f"Agreement value: {finding['agreement_value']}")
    print(f"Finding: {finding['message']}")

print("\n==========================================")
