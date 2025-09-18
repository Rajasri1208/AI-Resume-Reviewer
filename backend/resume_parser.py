# resume_parser.py
import docx
import PyPDF2
import io

def extract_text(file_bytes, filename: str) -> str:
    """
    Extract text from PDF or DOCX file.
    """
    text = ""
    try:
        name = filename.lower()
        if name.endswith(".pdf"):
            reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        elif name.endswith(".docx"):
            doc = docx.Document(io.BytesIO(file_bytes))
            for para in doc.paragraphs:
                text += para.text + "\n"
        else:
            text = file_bytes.decode("utf-8", errors="ignore")
    except Exception as e:
        text = f"Error reading file: {e}"
    return text.strip()



