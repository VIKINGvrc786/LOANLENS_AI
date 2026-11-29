import pymupdf


def extract_text_from_pdf(uploaded_file):
    """Extract selectable text from each page of an uploaded PDF."""
    uploaded_file.seek(0)
    pdf_bytes = uploaded_file.read()
    if not pdf_bytes:
        raise ValueError("The uploaded PDF is empty.")

    extracted_pages = []
    with pymupdf.open(stream=pdf_bytes, filetype="pdf") as document:
        if document.is_encrypted:
            raise ValueError("This PDF is password-protected.")
        for page_number, page in enumerate(document, start=1):
            extracted_pages.append({
                "page": page_number,
                "text": page.get_text("text").strip(),
            })

    if not extracted_pages:
        raise ValueError("No pages were found in this PDF.")
    return extracted_pages
