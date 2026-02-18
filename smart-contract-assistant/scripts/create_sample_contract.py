from docx import Document
import os

def create_sample_contract(output_path="data/sample_contract.docx"):
    doc = Document()
    doc.add_heading('Service Agreement', 0)

    doc.add_paragraph('This Agreement is made between Client A and Provider B.')

    doc.add_heading('1. Scope of Work', level=1)
    doc.add_paragraph(
        'Provider B agrees to deliver software development services including but not limited to: '
        'frontend development using React, backend development using Python/FastAPI, and database design.'
    )

    doc.add_heading('2. Payment Terms', level=1)
    doc.add_paragraph(
        'Client A shall pay Provider B a rate of $150 per hour.\n'
        'Invoices will be issued bi-weekly and payble within 15 days.'
    )

    doc.add_heading('3. Confidentiality', level=1)
    doc.add_paragraph(
        'Both parties create to keep all project details confidential for a period of 2 years after project completion.'
    )

    doc.add_heading('4. Termination', level=1)
    doc.add_paragraph(
        'Either party may terminate this agreement with written notice of 30 days.'
    )

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    doc.save(output_path)
    print(f"Sample contract created at {output_path}")

if __name__ == "__main__":
    create_sample_contract()
