import pytesseract
from PIL import Image
import cv2
import os
from pdf2image import convert_from_path
from docx import Document

# ✅ SET TESSERACT PATH (VERY IMPORTANT)
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


# --------------------------------------------------
# IMAGE PREPROCESSING (IMPROVED)
# --------------------------------------------------
def preprocess_image(image_path):
    img = cv2.imread(image_path)

    if img is None:
        print("❌ Failed to read image:", image_path)
        return None

    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Increase contrast
    gray = cv2.convertScaleAbs(gray, alpha=1.5, beta=0)

    # Noise removal
    gray = cv2.medianBlur(gray, 3)

    # Threshold
    _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)

    return thresh


# --------------------------------------------------
# OCR IMAGE
# --------------------------------------------------
def extract_text_from_image(image_path):
    try:
        processed_img = preprocess_image(image_path)

        if processed_img is None:
            return ""

        text = pytesseract.image_to_string(
            processed_img,
            config='--oem 3 --psm 6'
        )

        print("🟢 IMAGE OCR TEXT:", text[:200])

        return text.strip()

    except Exception as e:
        print("❌ Image OCR error:", e)
        return ""


# --------------------------------------------------
# OCR PDF
# --------------------------------------------------
def extract_text_from_pdf(pdf_path):
    text = ""

    try:
        images = convert_from_path(pdf_path)

        for i, img in enumerate(images):
            temp_path = f"temp_{i}.png"
            img.save(temp_path, "PNG")

            processed_img = preprocess_image(temp_path)

            if processed_img is not None:
                page_text = pytesseract.image_to_string(
                    processed_img,
                    config='--oem 3 --psm 6'
                )
                text += page_text + "\n"

            os.remove(temp_path)

        print("🟢 PDF OCR TEXT:", text[:200])

        return text.strip()

    except Exception as e:
        print("❌ PDF OCR error:", e)
        return ""


# --------------------------------------------------
# DOCX TEXT EXTRACTION (NO OCR)
# --------------------------------------------------
def extract_text_from_docx(docx_path):
    try:
        doc = Document(docx_path)
        text = "\n".join([para.text for para in doc.paragraphs])

        print("🟢 DOCX TEXT:", text[:200])

        return text.strip()

    except Exception as e:
        print("❌ DOCX error:", e)
        return ""


# --------------------------------------------------
# TXT FILE
# --------------------------------------------------
def extract_text_from_txt(txt_path):
    try:
        with open(txt_path, "r", encoding="utf-8") as f:
            text = f.read()

        print("🟢 TXT TEXT:", text[:200])

        return text.strip()

    except Exception as e:
        print("❌ TXT error:", e)
        return ""


# --------------------------------------------------
# MAIN FUNCTION
# --------------------------------------------------
def extract_text(file_path):
    ext = file_path.split('.')[-1].lower()

    print(f"📂 Processing file: {file_path} | Type: {ext}")

    if ext in ['png', 'jpg', 'jpeg']:
        return extract_text_from_image(file_path)

    elif ext == 'pdf':
        return extract_text_from_pdf(file_path)

    elif ext == 'docx':
        return extract_text_from_docx(file_path)

    elif ext == 'txt':
        return extract_text_from_txt(file_path)

    else:
        print("⚠️ Unsupported file type:", ext)
        return ""