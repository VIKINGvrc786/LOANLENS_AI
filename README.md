 <div align="center">

# LoanLens AI

### See Every Detail. Understand Every Commitment.

**A Borrower-Side Loan Understanding & Verification Companion**

[![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.67-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![PDF Processing](https://img.shields.io/badge/PDF-PyMuPDF-green)](https://pymupdf.readthedocs.io/)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-MVP-orange)]()

**An independent verification layer that helps borrowers understand loan documents, compare financial terms, calculate repayment obligations, and identify potential discrepancies before accepting a loan.**

</div>

---

## Table of Contents

1. [Overview](#1-overview)
2. [Problem Statement](#2-problem-statement)
3. [Our Solution](#3-our-solution)
4. [Core Features](#4-core-features)
5. [How LoanLens Works](#5-how-loanlens-works)
6. [System Architecture](#6-system-architecture)
7. [Financial Methodology](#7-financial-methodology)
8. [Indian Regulatory Context](#8-indian-regulatory-context)
9. [Technology Stack](#9-technology-stack)
10. [Project Structure](#10-project-structure)
11. [Installation and Setup](#11-installation-and-setup)
12. [Running the Application](#12-running-the-application)
13. [Example Scenario](#13-example-scenario)
14. [Limitations and Responsible Use](#14-limitations-and-responsible-use)
15. [Future Roadmap](#15-future-roadmap)
16. [Contributing](#16-contributing)
17. [License](#17-license)

---

## 1. Overview

LoanLens AI is a borrower-side financial document understanding and verification platform designed to make loan commitments easier to understand.

When individuals apply for loans, they may receive multiple documents, including:

- Key Facts Statement (KFS)
- Loan sanction letters
- Loan agreements
- Financial repayment schedules

Although important information is disclosed, borrowers may struggle to compare financial terms across documents, independently verify repayment calculations, understand additional charges, and identify information that requires clarification.

LoanLens addresses this problem through a structured document verification workflow.

Users upload their loan documents, extract important financial information, compare selected terms, independently calculate their EMI, and receive plain-language explanations of potential inconsistencies.

**LoanLens aims to make financial commitments more understandable before borrowers accept them.**

## 2. Problem Statement

Receiving a loan and understanding a loan are two different things.

Borrowers frequently encounter challenges such as:

| Challenge | Borrower Impact |
|---|---|
| Complex financial terminology | Difficulty understanding loan conditions |
| Multiple loan documents | Difficulty comparing financial terms |
| Processing fee variations | Uncertainty about applicable charges |
| Repayment calculations | Difficulty independently checking EMI |
| Missing or inconsistent information | Uncertainty about what requires clarification |
| Limited financial awareness | Difficulty identifying relevant questions before accepting a loan |

The problem is not necessarily the absence of financial disclosure.

The challenge is converting disclosed financial information into something borrowers can independently understand, compare and verify.

## 3. Our Solution

LoanLens AI introduces a borrower-side verification layer between receiving loan documents and accepting financial commitments.

It follows a five-stage process:

**UPLOAD → EXTRACT → CROSS-CHECK → CALCULATE → EXPLAIN & REPORT**

The platform:

1. Accepts loan-related PDF documents.
2. Extracts selected financial information using PyMuPDF and rule-based extraction.
3. Compares corresponding values across documents.
4. Independently calculates EMI using Python's Decimal arithmetic.
5. Identifies potential mismatches and incomplete information.
6. Generates understandable explanations and suggested questions for the lender.
7. Produces a downloadable Loan Clarity Report.

Unlike a conventional EMI calculator, LoanLens also works with information extracted directly from uploaded loan documents.

## 4. Core Features

### 4.1 Loan Document Processing

Upload loan-related PDF documents, including KFS and loan agreements.

The application extracts text and preserves page-level references wherever available.

### 4.2 Financial Information Extraction

The current extraction engine identifies selected financial fields:

| Financial Parameter | Description |
|---|---|
| Loan Amount | Principal amount of the loan |
| Interest Rate | Annual nominal interest rate |
| Loan Tenure | Repayment duration |
| Processing Fee | Applicable fee or fee percentage |

Extraction currently relies on regular expressions and predefined rules.

### 4.3 Cross-Document Verification

LoanLens compares extracted values across uploaded documents.

Verification results are classified into three categories:

- **MATCH:** Corresponding extracted values agree.
- **INCOMPLETE:** Required information is missing or unavailable for comparison.
- **POTENTIAL_MISMATCH:** Corresponding extracted values differ.

Each finding helps borrowers identify what requires further verification.

A potential mismatch is an indication for clarification, not proof of fraud, lender error or regulatory non-compliance.

### 4.4 Independent EMI Calculation

LoanLens independently calculates monthly repayments using a deterministic financial calculation engine.

The engine supports:

- Reducing-balance EMI calculations.
- Zero-interest loan calculations.
- Input validation.
- Decimal-based financial arithmetic.
- Two-decimal rounding using `ROUND_HALF_UP`.

### 4.5 Plain-Language Explanations

An offline, rule-based explanation engine converts verification findings into understandable summaries.

It also suggests relevant questions borrowers can ask their lenders.

The current MVP does not depend on an external LLM API.

### 4.6 Loan Clarity Report

Generate a downloadable report containing:

- Extracted financial information.
- Original loan terms.
- Adjusted scenario information, where applicable.
- Verification findings.
- Explanations of identified differences.
- Suggested questions for the lender.

---

## 5. How LoanLens Works

### End-to-End Workflow

```mermaid
flowchart TD
    A["Upload Loan Documents"] --> B["PDF Processing - PyMuPDF"]
    B --> C["Text Extraction"]
    C --> D["Rule-Based Financial Extraction"]
    D --> E["Structured Loan Information"]
    E --> F["Cross-Document Verification"]
    E --> G["Independent EMI Calculation"]
    F --> H["Verification Findings"]
    G --> I["Financial Results"]
    H --> J["Rule-Based Explanation Engine"]
    I --> J
    J --> K["Loan Clarity Report"]
    K --> L["Download Report"]
```

### Stage 1: Document Upload

Users upload relevant PDF documents through the Streamlit interface.

### Stage 2: PDF Processing

PyMuPDF processes uploaded documents and extracts text page by page.

### Stage 3: Financial Extraction

The extraction engine identifies selected fields using predefined regular-expression patterns.

Extracted information is structured for downstream processing.

### Stage 4: Verification

The verification module compares corresponding financial values between documents.

It identifies matching, incomplete and potentially inconsistent information.

### Stage 5: Financial Calculation

The financial engine independently calculates EMI using the extracted principal, interest rate and tenure.

### Stage 6: Explanation and Reporting

The explanation engine generates plain-language findings and suggested lender questions.

The report generator compiles the results into a downloadable Loan Clarity Report.

---

## 6. System Architecture

LoanLens follows a modular Python application architecture.

| Module | Responsibility |
|---|---|
| `app.py` | Streamlit application and user interface |
| `pdf_processor.py` | PDF text extraction using PyMuPDF |
| `loan_extractor.py` | Financial field extraction and source-page tracking |
| `verification.py` | Cross-document financial comparison |
| `financial_engine.py` | Independent EMI calculations |
| `explanation_engine.py` | Rule-based explanations and lender questions |
| `report_generator.py` | Loan Clarity Report generation |

### Architecture Principles

**Modularity:** Each major processing responsibility is separated into an independent module.

**Deterministic calculations:** Financial calculations use explicit mathematical logic rather than generated estimates.

**Traceability:** Extracted values retain source-page references wherever available.

**Offline explanations:** The current explanation engine does not require an external generative AI service.

**Borrower-centric design:** The system focuses on understanding financial commitments rather than making lending decisions.

---

## 7. Financial Methodology

### EMI Calculation

LoanLens uses the reducing-balance EMI formula:

\[
EMI = \frac{P \times r \times (1+r)^n}
{(1+r)^n-1}
\]

Where:

- \(P\) = Principal loan amount
- \(r\) = Monthly interest rate
- \(n\) = Total number of monthly instalments

The monthly interest rate is calculated as:

\[
r = \frac{\text{Annual Nominal Interest Rate}}{12 \times 100}
\]

The calculation engine uses Python's `Decimal` type to reduce floating-point precision issues in financial calculations.

For zero-interest loans:

\[
EMI = \frac{P}{n}
\]

### Financial Verification

The verification engine compares:

- Loan principal.
- Annual nominal interest rate.
- Loan tenure.
- Processing fee.

Processing fees may be represented as a fixed amount or derived from a percentage of the principal when sufficient information is available.

The application does not determine which conflicting contractual term is legally binding.

---

## 8. Indian Regulatory Context

LoanLens is designed with the Indian lending ecosystem in mind.

### Reserve Bank of India (RBI)

The RBI issued its circular on **Key Facts Statement (KFS) for Loans & Advances on 15 April 2024**.

The framework establishes standardized disclosure requirements for covered retail and MSME term loans.

Relevant aspects include:

- Disclosure of key loan information.
- Communication in a language understood by the borrower.
- Explanation and acknowledgement of KFS contents.
- Annual Percentage Rate (APR) disclosure.
- Amortisation schedule requirements.

Official RBI circular:

https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12663&Mode=0

### How LoanLens Complements Existing Regulations

| Existing Framework | LoanLens Contribution |
|---|---|
| KFS disclosure | Helps borrowers understand disclosed information |
| Loan agreements | Extracts selected financial terms |
| APR information | Future scope for additional analysis |
| Amortisation schedules | Future scope for detailed repayment verification |
| Standardized disclosures | Enables selected cross-document comparisons |

**Important:** LoanLens does not replace RBI requirements, lender disclosures, contractual documentation or professional financial advice.

It is an independent borrower-understanding tool that complements existing disclosure mechanisms.

---

## 9. Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Programming Language | Python 3.14 | Application logic |
| User Interface | Streamlit 1.67 | Interactive web application |
| PDF Processing | PyMuPDF | Document text extraction |
| Field Extraction | Python Regex | Financial information identification |
| Financial Calculations | Python Decimal | Precise EMI calculations |
| Verification | Python | Cross-document comparison |
| Reporting | Python | Loan Clarity Report generation |
| Version Control | Git & GitHub | Source code management |

---

## 10. Project Structure

```text
LOANLENS_AI/
│
├── backend/
│   ├── app.py
│   ├── pdf_processor.py
│   ├── loan_extractor.py
│   ├── verification.py
│   ├── financial_engine.py
│   ├── explanation_engine.py
│   ├── report_generator.py
│   │
│   ├── sample_documents/
│   │   ├── test_kfs.pdf
│   │   └── test_agreement.pdf
│   │
│   └── reports/
│
├── tests/
│   ├── test_pdf.py
│   ├── test_processor.py
│   ├── test_financial_engine.py
│   ├── test_verification.py
│   ├── test_agreement.py
│   └── test_loan_extractor.py
│
├── requirements.txt
├── LICENSE
└── README.md
```

The structure above represents the documented application layout. The remote GitHub repository should be synchronized with these source files.

---

## 11. Installation and Setup

### Prerequisites

- Python 3.14.x
- Git
- Visual Studio Code or another Python-compatible editor

### Step 1: Clone the Repository

```bash
git clone https://github.com/VIKINGvrc786/LOANLENS_AI.git
cd LOANLENS_AI
```

### Step 2: Create a Virtual Environment

**Windows PowerShell**

```powershell
python -m venv .venv
```

Activate the environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3: Install Dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Step 4: Run the Application

From the repository root:

```bash
python -m streamlit run backend/app.py
```

Open the local URL displayed by Streamlit, usually:

```text
http://localhost:8501
```

---

## 12. Running the Application

The typical borrower workflow is:

1. Launch the application.
2. Upload the relevant loan PDF documents.
3. Allow the application to extract financial information.
4. Review extracted values and source-page references.
5. Examine cross-document verification findings.
6. Review independently calculated EMI.
7. Read explanations and suggested lender questions.
8. Download the Loan Clarity Report.

---

## 13. Example Scenario

Consider a fictional borrower, Aarav Mehta, receiving a loan from a fictional financial institution, Navjyoti FinServe.

### Sample Loan Information

| Parameter | Value |
|---|---:|
| Loan Principal | ₹25,00,000 |
| Annual Interest Rate | 9.25% |
| Loan Tenure | 120 months |
| Repayment Method | Monthly reducing balance |
| Calculated EMI | ₹32,008.18 |

### Processing Fee Verification

Suppose the uploaded documents contain:

| Document | Processing Fee |
|---|---:|
| Key Facts Statement | 2% |
| Loan Agreement | 3% |

Calculated amounts:

- KFS processing fee: ₹50,000
- Agreement processing fee: ₹75,000
- Difference: ₹25,000

### Verification Result

| Parameter | Result |
|---|---|
| Loan Amount | MATCH |
| Interest Rate | MATCH |
| Loan Tenure | MATCH |
| Processing Fee | POTENTIAL_MISMATCH |

LoanLens highlights the processing-fee difference and suggests that the borrower clarify the applicable fee and associated taxes or other charges with the lender.

This result does not establish which fee is contractually payable.

**Note:** All borrower identities, lender names and sample financial documents used in the demonstration are fictional.

---

## 14. Limitations and Responsible Use

LoanLens is currently an MVP and has the following limitations:

1. **Text-based PDF dependency:** Regex-based extraction works best with supported text-based PDF layouts.
2. **Scanned documents:** OCR is not currently integrated.
3. **Limited extraction coverage:** Only selected financial fields are currently supported.
4. **Extraction accuracy:** Poorly formatted documents may produce incorrect or incomplete values.
5. **Rule-based explanations:** The current application does not use an external generative AI model.
6. **Limited financial scope:** APR, penal charges, insurance, prepayment conditions and other loan costs are not yet comprehensively evaluated.
7. **Production readiness:** Additional privacy, security, consent, retention and deletion controls are required before handling real borrower documents at production scale.

### Responsible Use

- A potential mismatch is not proof of fraud or wrongdoing.
- Extracted values must be checked against original documents.
- LoanLens does not provide legal or financial advice.
- LoanLens does not approve or reject loan applications.
- LoanLens does not assign credit scores or recommend lenders.
- LoanLens does not replace official lender documentation or RBI disclosure requirements.

The current hackathon demonstration uses synthetic documents and fictional borrower information. Never upload real PAN, Aadhaar, bank statements or other sensitive personal information into an unapproved demonstration environment.

---

## 15. Future Roadmap

The following capabilities are planned enhancements and are not represented as completed functionality.

- [ ] OCR support for scanned loan documents.
- [ ] Expanded extraction across different loan types.
- [ ] APR and total borrowing-cost analysis.
- [ ] Penal charges and late-payment fee verification.
- [ ] Prepayment and foreclosure condition analysis.
- [ ] Insurance and additional charge identification.
- [ ] Detailed amortisation schedule verification.
- [ ] Extraction confidence indicators.
- [ ] Multilingual borrower-friendly explanations.
- [ ] Carefully evaluated AI-assisted explanations grounded in extracted source evidence.
- [ ] Stronger privacy, encryption, consent and document deletion controls.

The long-term objective is to evolve LoanLens into a comprehensive borrower-side financial understanding platform.

---

## 16. Contributing

Contributions, suggestions and improvements are welcome.

1. Fork the repository.
2. Create a feature branch.

```bash
git checkout -b feature/your-feature
```

3. Implement and test your changes.
4. Commit your changes.

```bash
git commit -m "Add: describe your changes"
```

5. Push the branch.

```bash
git push origin feature/your-feature
```

6. Open a Pull Request describing your changes.

Please distinguish implemented functionality from proposed enhancements when updating the documentation.

---

## 17. License

This project is licensed under the **MIT License**.

See the [LICENSE](LICENSE) file for details.

---

## Acknowledgements

Built by **Team JUJUTSU TECH**.

Project: LoanLens AI  
Track: AI-Powered Financial Journeys  
Event: Paytm Build for India AI Hackathon

### Our Vision

Financial transparency should not end when a document is delivered.

Borrowers should be able to understand what they are signing, independently verify what they are paying, and ask informed questions before making financial commitments.

**LoanLens AI — See Every Detail. Understand Every Commitment.**

