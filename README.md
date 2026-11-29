# LoanLens AI

### See Every Detail. Understand Every Commitment.

**An independent borrower-side loan document understanding and verification prototype for India.**

LoanLens AI helps borrowers review selected financial terms in a Key Facts Statement (KFS) and loan agreement, explore repayment scenarios, identify potential differences in supported monetary fields, and prepare questions to clarify with their lender.

> **Project status:** Hackathon prototype. The public repository contains the Streamlit application and Python modules. The current code has a module-layout inconsistency that must be resolved before the application can be launched reliably; see [Current execution status](#current-execution-status).

---

## Contents

- [Problem](#problem)
- [What LoanLens Does](#what-loanlens-does)
- [Current Features](#current-features)
- [How It Works](#how-it-works)
- [Technology Stack and Model Approach](#technology-stack-and-model-approach)
- [Project Structure](#project-structure)
- [Financial Methodology](#financial-methodology)
- [Current Limitations](#current-limitations)
- [Current Execution Status](#current-execution-status)
- [Installation](#installation)
- [Example Scenario](#example-scenario)
- [Indian Regulatory Context](#indian-regulatory-context)
- [Privacy and Responsible Use](#privacy-and-responsible-use)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)

---

## Problem

Receiving a loan and understanding a loan are not the same thing.

A borrower may receive a KFS, sanction letter, loan agreement and repayment information. Important terms can be spread across these documents, expressed using different labels, or presented in financial language that is difficult to interpret.

LoanLens focuses on a specific part of this problem: helping borrowers understand selected disclosed loan terms and check whether supported monetary values in their KFS and loan agreement appear consistent.

The objective is not to accuse lenders or determine which contractual clause is legally binding. It is to make differences visible, show their source pages where available, and help borrowers ask informed questions.

## What LoanLens Does

The current application is designed around this workflow:

```text
UPLOAD → EXTRACT → CALCULATE → COMPARE → EXPLAIN → REPORT
```

1. Upload a KFS and a loan agreement in PDF format.
2. Extract selectable text from each PDF.
3. Identify supported loan fields using predefined patterns.
4. Calculate an illustrative EMI scenario from the KFS values.
5. Compare supported monetary fields between the two documents.
6. Display matching, incomplete and potentially mismatched fields.
7. Generate rule-based explanations and suggested lender questions.
8. Download a Loan Clarity Report in Markdown format.

The current workflow compares a KFS with a loan agreement. It does not yet provide a complete review of every loan document or every contractual condition.

## Current Features

### 1. PDF text extraction

- Accepts PDF uploads through the Streamlit interface.
- Uses PyMuPDF to extract selectable text page by page.
- Retains page numbers alongside extracted text.
- Detects cases where no selectable text is found and informs the user that OCR may be required.
- Rejects empty and password-protected PDFs.

**Current limitation:** Scanned/image-only PDFs are not processed through OCR.

### 2. Financial field extraction

The rule-based extractor contains patterns for the following fields:

| Field | Meaning |
|---|---|
| Loan amount | Principal or sanctioned loan amount |
| Annual interest rate | Stated nominal annual interest rate |
| APR | Annual Percentage Rate, when explicitly stated |
| Tenure | Loan tenure expressed in months |
| Processing fee percentage | Processing fee expressed as a percentage |
| Processing fee | Explicitly stated processing-fee amount |
| Documentation fee | Documentation or document charges |
| Stamp duty | Stamp duty or stamp charges |
| Insurance premium | Loan insurance premium or insurance charges |
| Foreclosure charge | Foreclosure fee or charges |
| Prepayment charge | Prepayment or part-payment charges |
| Late-payment fee | Late-payment fee or charges |
| Bounce charge | Cheque, NACH or ECS return charges |
| Penal charge | Penal or penalty charges |

The extractor uses regular expressions and predefined labels. It selects the first matching occurrence for a field and records the number of occurrences as extraction metadata.

When a processing-fee amount is not explicitly found, the extractor can estimate it from the stated fee percentage and loan amount. Such a value is marked internally as an estimate; it must not be mistaken for an amount explicitly printed by the lender.

The code also contains an extraction-quality helper that reports missing core fields, multiple possible occurrences and heuristic field coverage. This is a rule-based coverage indicator, not a calibrated probability of correctness. The current Streamlit interface does not expose this helper as a complete user-facing confidence workflow.

### 3. Cross-document verification

The verification module compares selected monetary fields in the KFS and loan agreement.

Each compared field receives one of three statuses:

| Status | Meaning |
|---|---|
| `MATCH` | Both documents contain the same extracted monetary value |
| `INCOMPLETE` | A comparable monetary value was not extracted from both documents |
| `POTENTIAL_MISMATCH` | Different monetary values were extracted |

The current comparison set includes loan amount and supported monetary charges, such as processing fee, documentation fee, stamp duty, insurance premium, foreclosure charge, prepayment charge, late-payment fee, bounce charge and penal charge.

**Important scope limitation:** Although the extractor can identify interest rate, APR and tenure, the current verification module does not compare those fields. It also does not compare percentage values as percentages. The current interface formats monetary differences in rupees, which is why the comparison routine is restricted to monetary values.

An `INCOMPLETE` result means that the application could not extract a comparable value from both documents. It does not automatically mean the lender failed to disclose a legally required charge.

A `POTENTIAL_MISMATCH` is a prompt for borrower review, not proof of error, fraud, illegality or misconduct.

### 4. Financial calculator

The financial engine calculates EMI using a fixed-rate, monthly reducing-balance formula.

The Streamlit interface takes the principal, annual interest rate and tenure extracted from the KFS as its initial values. Borrowers can adjust these values to explore illustrative repayment scenarios and reset the calculator to the original extracted values.

The interface displays:

- Estimated monthly EMI
- Estimated total repayment
- Estimated total interest

The financial module also includes functions for generating a month-by-month amortisation schedule and calculating totals from that schedule. The current interface does not display the full amortisation schedule.

**Calculation assumptions:** The calculator assumes a fixed annual interest rate and monthly reducing-balance repayment. Fees, taxes, insurance and other charges are excluded unless separately incorporated into the principal. It does not model floating-rate resets or lender-specific rate-reset rules.

### 5. Rule-based loan explanations

The explanation engine uses predefined Python logic to:

- Summarise matching, incomplete and potentially mismatched fields.
- Describe the values extracted from the KFS and agreement.
- Suggest questions a borrower can ask the lender.
- Include the selected repayment scenario in the summary.

The explanation engine works offline and does not call an external generative AI service.

### 6. Loan Clarity Report

The report generator creates a downloadable Markdown report containing:

- Loan overview
- Financial scenario
- Document-comparison findings
- Source-page references where available
- Plain-language summary
- Suggested questions for the lender
- Important limitations and clarifications

The report is informational and does not determine legal enforceability or provide professional financial advice.

---

## How It Works

```mermaid
flowchart TD
    A["Borrower uploads KFS and loan agreement"] --> B["Streamlit application"]
    B --> C["PyMuPDF: extract selectable text by page"]
    C --> D["Regex-based financial field extraction"]
    D --> E["Structured values and source-page references"]
    E --> F["Financial calculator"]
    E --> G["Monetary-field comparison"]
    F --> H["Repayment scenario"]
    G --> I["MATCH / INCOMPLETE / POTENTIAL_MISMATCH"]
    H --> J["Rule-based explanation engine"]
    I --> J
    J --> K["Markdown Loan Clarity Report"]
```

### Verification logic

For each supported monetary field:

1. Read the extracted value and source page from the KFS.
2. Read the corresponding extracted value and source page from the agreement.
3. Convert both values to decimal numbers where possible.
4. Mark the field `INCOMPLETE` if either value is unavailable or invalid.
5. Mark it `MATCH` when both values are equal.
6. Otherwise mark it `POTENTIAL_MISMATCH` and ask the borrower to confirm the applicable value with the lender.

The comparison is deliberately limited. It does not decide which document has legal priority, interpret all clauses, or establish regulatory non-compliance.

---

## Technology Stack and Model Approach

| Component | Technology | Role |
|---|---|---|
| Application language | Python | Application logic and orchestration |
| User interface | Streamlit | Uploads, calculator, findings and report download |
| PDF processing | PyMuPDF | Extracts selectable PDF text page by page |
| Field extraction | Python regular expressions | Identifies values following supported text patterns |
| Financial arithmetic | Python `Decimal` | Decimal-based EMI and monetary calculations |
| Verification | Python rules | Compares supported monetary values |
| Explanations | Predefined Python rules | Produces summaries and lender questions |
| Version control | Git and GitHub | Source-code management |

### Is a machine-learning model used?

**No trained machine-learning model or external LLM is used in the current implementation.**

The current application is a deterministic, rule-based document and financial verification prototype:

- PyMuPDF extracts text; it is not an OCR or language model.
- Regex identifies supported financial fields.
- Python rules compare extracted values.
- The financial engine calculates EMI mathematically.
- The explanation engine uses predefined templates and conditions.

This design keeps the current financial calculations reproducible. Future AI-assisted extraction or explanations should remain grounded in the original document text and page references. Financial calculations and verification rules should remain deterministic and independently testable.

---

## Project Structure

The current default branch stores the application modules at the repository root:

```text
LOANLENS_AI/
├── app.py
├── pdf_processor.py
├── loan_extractor.py
├── verification.py
├── financial_engine.py
├── explanation_engine.py
├── report_generator.py
├── requirements.txt
├── PRIVACY_NOTICE.md
├── LICENSE
├── README.md
├── test_pdf.py
├── test_agreement.py
├── test_processor.py
├── test_loan_extractor.py
├── test_financial_engine.py
└── test_verification.py
```

The `test_*.py` files currently include sample-PDF generation and manual execution scripts. They should not be interpreted as a complete automated unit-test suite. Some scripts expect a `sample_documents/` directory and generated sample PDFs.

---

## Financial Methodology

### Reducing-balance EMI

The financial engine uses the standard reducing-balance EMI formula:

`EMI = [P × r × (1 + r)^n] / [(1 + r)^n − 1]`

Where:

- `P` = Principal amount
- `r` = Monthly interest rate
- `n` = Number of monthly instalments

The monthly rate is:

`r = Annual nominal interest rate (%) / 1200`

For a zero-interest loan:

`EMI = P / n`

The implementation uses Python's `Decimal` type and rounds monetary results to two decimal places using `ROUND_HALF_UP`.

### Financial scope

The calculator currently models a fixed-rate loan with monthly repayments. It does not calculate APR from all charges, determine the contractual interest rate, model floating-rate changes, or independently verify lender amortisation statements.

The repayment and interest figures shown in the app are estimates based on the entered scenario. They should be checked against the lender's repayment schedule.

---

## Current Limitations

The current prototype has the following limitations:

1. **Selectable text only:** Image-only or scanned PDFs require OCR, which is not integrated.
2. **Pattern-dependent extraction:** Regex patterns may miss values when lenders use unfamiliar labels, tables, layouts or wording.
3. **First occurrence selection:** When multiple values appear for one field, the first occurrence is selected as the primary candidate. Multiple occurrences are recorded as metadata but require manual review.
4. **Limited verification scope:** The comparison engine checks selected monetary fields only. Interest rate, APR, tenure and percentage fields are not cross-checked.
5. **Incomplete-field interpretation:** A field not found in selectable text is marked incomplete; the application does not determine whether the field is legally required or applicable to that particular loan.
6. **Derived fee amounts:** A processing-fee amount can be estimated from a percentage and principal when no explicit amount is extracted.
7. **Fixed-rate calculator:** Floating-rate changes, benchmark resets and lender-specific reset behaviour are not modelled.
8. **Report format:** The downloadable report is Markdown, not a digitally certified or lender-approved document.
9. **Test coverage:** Existing scripts are limited and do not constitute comprehensive automated testing across lender formats.
10. **Production readiness:** Consent, security, retention, deletion, access control and operational support require additional implementation and validation.

---

## Current Execution Status

The code and README currently have a packaging inconsistency:

- `app.py` imports modules using paths such as `backend.pdf_processor`.
- `verification.py` also imports from `backend.loan_extractor`.
- The committed Python modules are currently stored at the repository root.
- The default branch does not currently contain a `backend/` package or its `__init__.py` file.

As a result, the application is **not verified to launch from the current checked-in directory structure**. The import layout must be made consistent before using the run command below. One option is to move the application modules into a `backend/` package and add `backend/__init__.py`; another is to update the imports to match the root-level layout. The test scripts and sample-document paths should be aligned at the same time.

---

## Installation

### Prerequisites

- Python installed locally
- Git
- A terminal or PowerShell
- A code editor such as Visual Studio Code

Python and dependency versions are not pinned in the current `requirements.txt`. Use a virtual environment and validate compatibility in your development environment.

### 1. Clone the repository

```bash
git clone https://github.com/VIKINGvrc786/LOANLENS_AI.git
cd LOANLENS_AI
```

### 2. Create and activate a virtual environment

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The current `requirements.txt` lists Streamlit and PyMuPDF.

### 4. Resolve the import layout, then launch

After making the module imports consistent with the committed directory structure:

```bash
python -m streamlit run app.py
```

Streamlit normally prints a local URL in the terminal. The application should not be considered runnable until the import-layout issue and required sample/test paths have been checked.

---

## Example Scenario

The following is a fictional illustration, not a real borrower or lender case.

Assume a loan has these terms:

| Parameter | KFS | Loan agreement |
|---|---:|---:|
| Loan amount | ₹25,00,000 | ₹25,00,000 |
| Annual interest rate | 9.25% | 9.25% |
| Tenure | 120 months | 120 months |
| Processing fee | 2% | 3% |

If the processing-fee percentage is applied to the full loan amount:

- KFS fee estimate: ₹50,000
- Agreement fee estimate: ₹75,000
- Difference: ₹25,000

LoanLens can highlight a potential difference in the extracted monetary fee values and suggest that the borrower ask the lender to confirm the applicable fee in writing.

This example does not establish which document controls, whether the fee is payable, or whether a regulatory breach has occurred. Taxes, fee bases, waivers and other contractual conditions may affect the final amount.

---

## Indian Regulatory Context

LoanLens is designed for the Indian lending context and references the Reserve Bank of India's Key Facts Statement framework.

The RBI circular **Key Facts Statement (KFS) for Loans & Advances**, dated 15 April 2024, sets out standardised disclosure requirements for covered retail and MSME term loans. The framework includes disclosure of key loan terms, APR and repayment information.

Official RBI circular:

- [RBI — Key Facts Statement for Loans & Advances](https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12663&Mode=0)

LoanLens is an informational tool intended to help borrowers review selected information in their documents. It does not replace the lender's disclosures, RBI requirements, the loan agreement, a legal review or professional financial advice.

---

## Privacy and Responsible Use

Loan documents may contain personal and financial information. Do not upload real PAN, Aadhaar, bank statements or other sensitive personal information into an unapproved demonstration or hosting environment.

Read the project's [Privacy Notice](PRIVACY_NOTICE.md) before testing.

The privacy notice identifies important safeguards that are not yet implemented in the prototype, including an upload-time consent gate, production security controls, a deletion mechanism and a published support contact. The notice is not evidence that these controls are already operational.

Before a public launch, the project requires appropriate privacy, security, consent, retention, deletion and access-control review.

### Responsible-use principles

- Verify extracted values against the original PDF.
- Treat missing information as an extraction or comparison limitation until manually checked.
- Treat potential mismatches as questions for clarification, not proof of wrongdoing.
- Do not use the tool to approve or reject loans.
- Do not treat the report as legal advice or a substitute for lender confirmation.

---

## Roadmap

The following are potential future improvements and are not represented as completed features.

- [ ] Resolve and standardise the Python package/import structure.
- [ ] Add automated tests with representative KFS and agreement samples.
- [ ] Add OCR for scanned PDFs.
- [ ] Improve extraction for tables, varied layouts and lender-specific terminology.
- [ ] Add user-visible extraction quality and ambiguity review.
- [ ] Compare interest rates, APR, tenure and percentage-based fields with correct units.
- [ ] Add complete APR and total-cost-of-borrowing analysis.
- [ ] Analyse floating-rate benchmarks, spreads and reset clauses.
- [ ] Expand amortisation and repayment-schedule verification.
- [ ] Add disbursement reconciliation and optional bank-credit matching.
- [ ] Add multilingual borrower explanations.
- [ ] Evaluate source-grounded AI explanations while keeping calculations deterministic.
- [ ] Implement and test consent, encryption, retention, deletion and access controls.
- [ ] Add deployment configuration and operational monitoring.

---

## Contributing

Contributions and feedback are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Make changes and add tests where applicable.
4. Run the relevant checks locally.
5. Submit a pull request describing the change and its limitations.

Please distinguish working functionality from planned enhancements in code and documentation.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

---

## Acknowledgements

Built by **Team JUJUTSU TECH**.

**Project:** LoanLens AI  
**Track:** AI-Powered Financial Journeys  
**Event:** Paytm Build for India AI Hackathon

### Our Vision

Financial transparency should not end when a document is delivered. Borrowers should be able to understand what they are signing, independently review what they may have to pay, and ask informed questions before making a financial commitment.

**LoanLens AI — See Every Detail. Understand Every Commitment.**
