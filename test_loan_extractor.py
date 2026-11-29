
from backend.pdf_processor import extract_text_from_pdf
from backend.loan_extractor import extract_loan_details


def read_pdf(path):
    with open(path, "rb") as pdf:
        return extract_text_from_pdf(pdf)


kfs_pages = read_pdf("sample_documents/test_kfs.pdf")
agreement_pages = read_pdf("sample_documents/test_agreement.pdf")

kfs_details = extract_loan_details(kfs_pages)
agreement_details = extract_loan_details(agreement_pages)

print("\n===== KFS EXTRACTION =====")
for key, value in kfs_details.items():
    print(f"{key}: {value}")

print("\n===== AGREEMENT EXTRACTION =====")
for key, value in agreement_details.items():
    print(f"{key}: {value}")
