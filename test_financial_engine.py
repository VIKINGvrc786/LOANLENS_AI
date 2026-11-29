
from backend.financial_engine import calculate_emi


# Fictional LoanLens AI demo loan
principal = 2500000
annual_interest_rate = 9.25
tenure_months = 120

emi = calculate_emi(
    principal,
    annual_interest_rate,
    tenure_months
)

print("===== LOANLENS AI FINANCIAL ENGINE =====")
print(f"Principal: Rs. {principal:,.2f}")
print(f"Annual Interest Rate: {annual_interest_rate}%")
print(f"Tenure: {tenure_months} months")
print(f"Monthly EMI: Rs. {emi:,.2f}")

print("========================================")
