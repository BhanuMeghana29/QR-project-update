import pytesseract
from PIL import Image
from pdf2image import convert_from_path
import PyPDF2
from docx import Document
from pptx import Presentation

# Tesseract path
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# Poppler path for OCR PDFs
POPPLER_PATH = r"C:\poppler-25.12.0\Library\bin"


def extract_text(file_path):

    text = ""
    file_path_lower = file_path.lower()

    # -------------------------
    # TXT files
    # -------------------------
    if file_path_lower.endswith(".txt"):
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()

    # -------------------------
    # DOCX files
    # -------------------------
    elif file_path_lower.endswith(".docx"):
        doc = Document(file_path)
        text = "\n".join([para.text for para in doc.paragraphs])

    # -------------------------
    # PPTX files
    # -------------------------
    elif file_path_lower.endswith(".pptx"):
        prs = Presentation(file_path)
        slides_text = []

        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    slides_text.append(shape.text)

        text = "\n".join(slides_text)

    # -------------------------
    # PDF files
    # -------------------------
    elif file_path_lower.endswith(".pdf"):

        # First try direct PDF text extraction
        try:
            with open(file_path, "rb") as pdf_file:
                reader = PyPDF2.PdfReader(pdf_file)

                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text

        except Exception:
            text = ""

        # If no text extracted → use OCR
        if len(text.strip()) < 20:
            print("PDF appears scanned → using OCR")

            pages = convert_from_path(file_path, poppler_path=POPPLER_PATH)

            for page in pages:
                text += pytesseract.image_to_string(page)

    # -------------------------
    # Images
    # -------------------------
    else:
        try:
            image = Image.open(file_path)
            text = pytesseract.image_to_string(image)
        except Exception:
            text = ""

    return text.strip()