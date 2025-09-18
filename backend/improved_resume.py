# improved_resume.py
from docx import Document
import os

TEMPLATES_DIR = os.path.join(os.path.dirname(__file__), "templates")

def generate_improved_resume(improved_text: str, output_path: str = "Improved_Resume.docx", template: str = "simple"):
    """
    template: 'simple' (default, plain), 'modern' (different heading levels),
              or name of a docx file in templates directory (e.g., 'template1.docx')
    """
    # If user requested a file-based template
    if template and template.endswith(".docx"):
        template_path = os.path.join(TEMPLATES_DIR, template)
        if os.path.exists(template_path):
            doc = Document(template_path)
        else:
            doc = Document()
    else:
        doc = Document()

    for block in improved_text.splitlines():
        block = block.strip()
        if not block:
            continue

        # headings
        if block.isupper() and len(block.split()) <= 6:
            doc.add_heading(block.title(), level=1 if template != "modern" else 2)
        # bullets
        elif block.startswith("•") or block.startswith("-") or block.startswith("*"):
            doc.add_paragraph(block[1:].strip(), style="List Bullet")
        else:
            doc.add_paragraph(block)

    doc.save(output_path)
    return output_path


