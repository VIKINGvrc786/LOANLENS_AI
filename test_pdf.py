
import pymupdf


doc = pymupdf.open()

page = doc.new_page()

page.insert_text(
    (72, 72),
    "NAVJYOTI FINSERVE - SAMPLE KFS\n"
    "Borrower: Aarav Mehta\n"
    "Loan Amount: Rs. 2500000\n"
    "Interest Rate: 9.25 percent per annum\n"
    "Loan Tenure: 120 months\n"
    "Processing Fee: 2 percent"
)

doc.save("sample_documents/test_kfs.pdf")
doc.close()

print("Sample KFS PDF created successfully!")
