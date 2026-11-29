# LoanLens AI v2 — Backend Upgrade 1

## Files to replace

Copy these complete files into your existing project:

1. `backend/loan_extractor.py` → replace the existing `backend/loan_extractor.py`
2. `backend/verification.py` → replace the existing `backend/verification.py`
3. `tests/test_loanlens_v2.py` → add this new test file inside your existing `tests/` folder

Do not replace `backend/app.py`. No frontend file was changed.

## What this upgrade adds

- Label-led extraction for loan amount and net disbursed amount
- Annual interest rate and APR as separate fields
- Fixed/floating interest type
- Tenure in months or years (years are converted to months)
- EMI
- Processing fee amount and percentage
- Insurance premium, stamp duty and documentation fee
- Foreclosure, prepayment, penal, late-payment and bounce charges
- Separate percentage fields for percentage-based charges
- Source page numbers for extracted fields
- Cross-document comparison with MATCH, POTENTIAL_MISMATCH and INCOMPLETE statuses

## Important limitations

- Extraction is still regex/rule-based and works only on selectable text in supported English labels.
- OCR and Marathi/Hindi field extraction are not included.
- Charge clauses with unusual wording, conditional formulas, tables or complex fee bases may not be extracted.
- A percentage-based fee is not automatically converted into a rupee amount unless the processing-fee percentage and loan amount are both extracted.
- A potential mismatch is not proof of fraud, error or illegality.
- APR is extracted and compared as disclosed; this version does not independently certify APR.
- Net disbursal is extracted only when an explicit supported label/value is found.

## Test command

Run from your project root in the activated virtual environment:

```powershell
python -m unittest discover -s tests -v
```

The new isolated test suite was run here: **17 tests passed**.

After replacing the two backend files, run your full existing test suite too. The existing app UI has not been modified; it may show additional comparison rows because the backend now returns more supported fields.
