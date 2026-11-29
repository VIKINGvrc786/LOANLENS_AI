from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")


def money(value):
    return Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)


def calculate_emi(principal, annual_interest_rate, tenure_months):
    """Calculate EMI for a fixed-rate, monthly reducing-balance loan."""
    principal = Decimal(str(principal))
    annual_interest_rate = Decimal(str(annual_interest_rate))
    tenure_months = int(tenure_months)

    if principal <= 0:
        raise ValueError("Loan principal must be positive.")
    if annual_interest_rate < 0 or annual_interest_rate > 100:
        raise ValueError("Annual interest rate must be between 0 and 100%.")
    if tenure_months <= 0 or tenure_months > 600:
        raise ValueError("Tenure must be between 1 and 600 months.")

    monthly_rate = annual_interest_rate / Decimal("1200")
    if monthly_rate == 0:
        emi = principal / Decimal(tenure_months)
    else:
        factor = (Decimal("1") + monthly_rate) ** tenure_months
        emi = principal * monthly_rate * factor / (factor - Decimal("1"))

    return money(emi)


def generate_amortization_schedule(principal, annual_interest_rate, tenure_months):
    """Return a month-by-month schedule using rounded EMI and final adjustment."""
    balance = money(principal)
    annual_rate = Decimal(str(annual_interest_rate))
    tenure_months = int(tenure_months)
    emi = calculate_emi(balance, annual_rate, tenure_months)
    monthly_rate = annual_rate / Decimal("1200")
    rows = []

    for month in range(1, tenure_months + 1):
        interest = money(balance * monthly_rate)
        principal_paid = money(emi - interest)
        payment = emi

        if month == tenure_months or principal_paid >= balance:
            principal_paid = balance
            payment = money(principal_paid + interest)

        closing_balance = money(max(Decimal("0"), balance - principal_paid))
        rows.append({
            "Month": month,
            "Opening Balance": balance,
            "EMI": payment,
            "Principal": principal_paid,
            "Interest": interest,
            "Closing Balance": closing_balance,
        })
        balance = closing_balance
        if balance == 0:
            break

    return rows


def calculate_loan_totals(principal, annual_interest_rate, tenure_months):
    schedule = generate_amortization_schedule(
        principal, annual_interest_rate, tenure_months
    )
    total_paid = money(sum((row["EMI"] for row in schedule), Decimal("0")))
    total_interest = money(sum((row["Interest"] for row in schedule), Decimal("0")))
    return {
        "emi": schedule[0]["EMI"],
        "total_repayment": total_paid,
        "total_interest": total_interest,
        "schedule": schedule,
    }
