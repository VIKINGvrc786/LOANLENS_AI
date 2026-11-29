
# LoanLens AI — Privacy Notice

**Version:** 1.0  
**Status:** Prototype notice  
**Last updated:** 29 November 2026

## 1. What LoanLens AI does

LoanLens AI helps users understand and compare personal-loan documents, including Key Facts Statements (KFS) and loan agreements.

The prototype extracts selected loan terms, calculates illustrative EMI values, identifies potential differences, and generates an explanatory report.

It does not approve loans, provide credit scores, change loan agreements, or make lending decisions.

## 2. Information processed

When a user uploads loan documents, the prototype may process:

- Loan amount
- Interest rate and APR, when explicitly stated
- Loan tenure
- Processing fees
- Other supported charges
- Text and page references from uploaded documents

Uploaded documents may contain personal information beyond the fields required for analysis. Users should use synthetic or redacted documents during prototype testing.

## 3. Why information is processed

Document information is processed only to:

- Extract supported loan terms
- Compare information between uploaded documents
- Calculate illustrative repayment figures
- Explain potential differences
- Generate a loan clarity report

## 4. Consent

Before a production launch, users must receive a clear privacy notice and provide affirmative consent before document processing begins.

The current prototype does not yet implement an upload-time consent gate. This notice alone does not create or record consent.

## 5. Storage and retention

The current prototype processes uploaded PDFs in application memory for analysis. The project must be reviewed for temporary files, application logs, report files, caches and hosting-provider retention before real customer documents are accepted.

A production version should:

- Avoid retaining original PDFs unless necessary.
- Define a short, documented retention period.
- Provide a deletion mechanism.
- Delete derived files and extracted data when the applicable retention period ends or a valid deletion request is completed.
- Avoid storing document contents in application logs.

No claim of automatic deletion should be made until it has been implemented and tested.

## 6. Security

Before production use, LoanLens AI must implement and test:

- Encryption in transit using HTTPS.
- Appropriate encryption at rest.
- Access control and least-privilege permissions.
- Secure temporary-file handling.
- Secrets management.
- Security logging that avoids sensitive document contents.
- Backup and deletion procedures.
- Vulnerability and dependency reviews.

The local hackathon prototype is not certified or represented as production-secure.

## 7. Sharing

LoanLens AI should not sell borrower documents or share them with lenders, advertisers or other third parties for unrelated purposes.

Any future service provider or integration must be disclosed, reviewed and governed by appropriate agreements and user notices.

## 8. User rights and requests

A production service should provide a way to request:

- Access to relevant personal information.
- Correction of inaccurate personal information.
- Deletion, where applicable.
- Withdrawal of consent, where applicable.
- Information about data handling.

A published contact address and a documented request-handling process must be added before public launch.

## 9. Errors and complaints

LoanLens AI extraction can be incomplete or incorrect.

Users should compare extracted values with the original lender documents and seek clarification from the lender before relying on any disputed term.

A production release must publish a support contact, complaint process and response timelines.

## 10. Important limitation

LoanLens AI is an informational document-understanding tool. It is not a law firm, lender, financial adviser or regulatory authority.

Potential mismatches are not proof of fraud, illegality or lender misconduct. Users should obtain written clarification from the lender.

## 11. Contact

**Product:** LoanLens AI  
**Support contact:** To be published before public launch.
