# Farmer Borrower Problem and LoanLens Product Scope

## 1. Product direction

LoanLens AI is a borrower-side loan-transparency tool. Its farmer-focused direction is to help agricultural borrowers understand terms recorded in loan documents, compare key disclosures, identify questions to ask a lender, and eventually assess whether a proposed repayment schedule fits the timing of farm and household cash flows.

The product is not a loan marketplace, credit-score engine, loan-eligibility predictor, lender decision system, or guarantee of loan approval. It must not encourage borrowing or recommend a lender based on incomplete borrower data.

## 2. The farmer's borrowing problem

Agricultural income is often seasonal, while loan obligations and household expenses may occur throughout the year. Harvest is not necessarily the date cash is received: produce may need to be transported, graded, stored, sold and settled by a buyer before money reaches the farmer.

Common borrower-side friction points include:

- **Cash-flow mismatch:** monthly instalments can fall due before crop-sale proceeds arrive.
- **Uncertain receipts:** yield, market price, weather, transport costs and buyer-payment timing can change.
- **Fragmented borrowing:** obligations may span a bank, cooperative, NBFC, microfinance institution, gold-loan provider, input supplier, equipment dealer or informal source.
- **Disbursement uncertainty:** sanctioned amount, deductions and amount actually credited may differ. Each deduction should be understood and checked against source records.
- **Fee and insurance opacity:** processing charges, insurance premiums, stamp duty, documentation fees and other charges can be difficult to distinguish.
- **Collateral exposure:** land/property mortgages, gold pledges, machinery hypothecation and crop/warehouse-related security have different terms and consequences if repayment fails.
- **Refinancing pressure:** a new loan used to repay an existing obligation can increase total cost and reduce cash available for cultivation and household needs.
- **Limited document literacy:** technical terms and language barriers can make interest, APR, tenure, default charges, insurance, guarantees and security clauses difficult to understand.

These are problem areas to validate with farmers and local financial-service stakeholders, not assumptions about every farmer or every loan.

## 3. Common borrowing categories

| Borrowing category | Typical purpose | Review considerations |
|---|---|---|
| Crop / cultivation working capital | Seeds, fertiliser, pesticides, labour, irrigation and seasonal inputs | Crop cycle, sanctioned limit, drawdown, interest, renewal and repayment dates |
| Farm equipment / machinery term loan | Tractor, pump, harvester or other equipment | Down payment, financed amount, instalments, hypothecation, insurance and maintenance |
| Irrigation and farm infrastructure | Borewell, drip irrigation, storage, fencing or farm improvements | Disbursement stages, asset security and useful life |
| Allied-activity finance | Dairy, poultry, fisheries, livestock or related activity | Income-generation cycle, operating costs, security and repayment period |
| Post-harvest / marketing finance | Storage, grading, transport or waiting for sale proceeds | Produce security, storage charges, sale timing and buyer settlement |
| Gold / property / other asset-backed borrowing | Emergency liquidity or working capital | Pledged/mortgaged asset, valuation, interest, renewal and default terms |
| Informal or supplier credit | Inputs, labour advances or urgent household/farm needs | Actual amount received, embedded price/interest, due date and payment evidence |

LoanLens should not imply that all categories are covered by one regulatory product or repayment rule. Product-specific terms and applicable lender rules must be checked independently.

## 4. Mortgages, collateral and leverage

- **Mortgage:** security over immovable property, commonly land or a building. The borrower should identify the property described, secured obligations, parties and consequences stated in the documents.
- **Hypothecation:** a charge over movable assets such as machinery, equipment, vehicles or, where documented, crops/receivables. The borrower may retain possession while the lender has contractual security rights.
- **Pledge:** security involving delivery of possession or control of an asset such as gold, subject to the applicable arrangement.
- **Guarantee:** another person or entity may undertake liability if the borrower defaults, according to the guarantee terms.
- **Leverage:** borrowed money can finance productive activity, but it also creates obligations. If revenue falls or arrives late, debt payments can consume money needed for inputs, household essentials and the next crop cycle.

LoanLens should explain wording and point to the relevant page. It must not determine ownership, title validity, enforceability, legal priority or the outcome of recovery proceedings.

## 5. What the current prototype does

The checked-in prototype currently provides a general loan-document review workflow:

1. Upload a Key Facts Statement (KFS) and loan agreement as PDFs.
2. Extract selectable PDF text page by page using PyMuPDF.
3. Identify supported loan and charge fields using regular-expression rules.
4. Retain source-page references for extracted fields.
5. Compare selected fields across documents and label them `MATCH`, `POTENTIAL_MISMATCH` or `INCOMPLETE`.
6. Calculate an indicative monthly reducing-balance EMI from principal, rate and tenure.
7. Provide rule-based explanations, borrower questions and downloadable clarity reports.
8. Present the interface and reports through the available locale bundles.

This can help a farmer or another borrower inspect supported values in a KFS and agreement. It does not currently reconcile actual bank disbursements, interpret all collateral clauses, aggregate household debts or determine affordability.

## 6. Farmer-specific capabilities not implemented yet

The following are proposed extensions, not completed features:

- Crop/activity calendar for sowing, input, harvest, sale and expected payment dates.
- Farm cash-flow inputs for expected and actual yield, sale price, expenses and delayed receipts.
- Household essentials, next-season reserves and other debt obligations in one cash-flow view.
- Multiple-loan register covering formal and informal obligations.
- Comparison of monthly, seasonal and harvest/sale-receipt-aligned repayment scenarios.
- Stress tests for lower yield, lower prices, higher input costs and delayed buyer settlement.
- Explanation of mortgage, pledge, hypothecation and guarantee clauses with source-page references.
- Disbursement reconciliation between sanctioned amount, deductions, net disbursal and bank-credit evidence.
- OCR for scanned/image-only documents and stronger multilingual document extraction.

## 7. Proposed farmer workflow

```mermaid
flowchart TD
    A[Farmer uploads KFS and agreement] --> B[Extract fields with page references]
    B --> C[Compare loan amount, rate, tenure and charges]
    C --> D[Explain findings in selected language]
    D --> E[Farmer reviews collateral and lender questions]
    E --> F[Optional farm and household cash-flow inputs]
    F --> G[Map expenses and expected cash receipts]
    G --> H[Compare repayment scenarios]
    H --> I[Stress-test yield, price and payment delays]
    I --> J[Generate an informational report]
    J --> K[Farmer discusses contractual changes with lender]
```

The current prototype covers document review and general monthly EMI only. Farm cash-flow and seasonal repayment portions are future work.

## 8. Design and safety requirements

1. Keep source values, translated explanations and calculated estimates visibly distinct.
2. Show the original document page for every extracted field wherever available.
3. Never silently convert an absent field into zero or treat extraction failure as proof that a lender omitted a required disclosure.
4. Treat a mismatch as a prompt for human review, not proof of fraud, illegality or misconduct.
5. Do not infer eligibility, creditworthiness or probability of default.
6. Keep proposed repayment scenarios separate from the signed contractual schedule. A calculator cannot amend a loan; the lender must approve any change.
7. Do not treat expected harvest revenue as guaranteed cash. Include downside scenarios and reserves for farm operations and household essentials.
8. Do not promise that collateral is safe from enforcement or provide legal conclusions.
9. Preserve original contractual wording and numeric values when translating. Use reviewed financial terminology and an English fallback when a translation is missing.
10. Do not upload or retain real identity documents or bank records in a public demo without appropriate consent, security, retention and deletion controls.

## 9. Suggested implementation sequence

| Priority | Workstream | Acceptance evidence |
|---|---|---|
| 1 | Validate existing multilingual document-review flow | Tests for locale loading, fallback, numeric invariance and report generation |
| 2 | Improve extraction and ambiguity review | Representative KFS/agreement fixtures, source-page checks and uncertain-field handling |
| 3 | Add farmer loan profile and multiple-debt register | User-tested fields and separation of formal/informal obligations |
| 4 | Add crop-cycle cash-flow planner | Tested monthly/seasonal calculations and downside scenarios |
| 5 | Add repayment schedule comparison | Transparent assumptions, total repayment and cash-shortfall comparison |
| 6 | Add collateral/disbursement review | Clause/page evidence, human review and no unsupported legal conclusions |
| 7 | Field validation | Feedback from farmers, agricultural extension workers and lending-domain reviewers |

## 10. Regulatory boundary

Agricultural loan products and repayment terms differ by lender, facility, borrower activity and applicable directions. Kisan Credit Card (KCC) is one product category, not a label for every agricultural loan. The prototype should reference official RBI directions and lender documents for the specific product and sanction date. It must not generalise a KCC rule to equipment loans, gold loans, informal credit or all farmers.

LoanLens is an informational aid. It is not a lender, legal adviser, financial adviser, credit bureau or substitute for the signed agreement and lender confirmation.
