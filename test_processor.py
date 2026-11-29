
from backend.pdf_processor import extract_text_from_pdf


with open("sample_documents/test_kfs.pdf", "rb") as pdf:
    pages = extract_text_from_pdf(pdf)

for page in pages:
    print(f"\n--- PAGE {page['page']} ---")
    print(page["text"])
