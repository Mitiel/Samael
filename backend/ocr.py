import pdfplumber
import pytesseract
from PIL import Image
import io
import shutil
import os
import sys

# Tesseract Handling
# 1. Check PATH
# 2. Check local 'bin/tesseract' folder (portable)
TESSERACT_CMD = shutil.which("tesseract")

if not TESSERACT_CMD:
    # Check for portable version in current directory or bin/
    # This allows user to drop a portable tesseract here
    potential_paths = [
        os.path.join(os.getcwd(), "tesseract", "tesseract.exe"),
        os.path.join(os.getcwd(), "bin", "tesseract", "tesseract.exe"),
        r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    ]
    for p in potential_paths:
        if os.path.exists(p):
            TESSERACT_CMD = p
            break

if TESSERACT_CMD:
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD
    TESSERACT_AVAILABLE = True
else:
    TESSERACT_AVAILABLE = False


def extract_text_from_page(page_obj):
    """
    Extracts text from a pdfplumber page object.
    Returns the text string.
    """
    try:
        text = page_obj.extract_text()
        return text if text else ""
    except Exception as e:
        print(f"Error extracting text: {e}")
        return ""

def needs_ocr(text, threshold=50):
    """
    Determines if the page needs OCR based on text length.
    If extracted text is very short, it's likely an image scan.
    """
    cleaned = text.strip().replace(" ", "")
    return len(cleaned) < threshold

def perform_ocr(page_obj):
    """
    Converts page to image and runs Tesseract OCR.
    """
    if not TESSERACT_AVAILABLE:
        # Cannot print to GUI here easily, but we log to console.
        # Ideally, we should notify user once.
        return ""

    try:
        # Render page to image (high resolution for better OCR)
        im = page_obj.to_image(resolution=300)
        pil_image = im.original

        # Run OCR
        text = pytesseract.image_to_string(pil_image, lang='por+eng')
        return text
    except Exception as e:
        print(f"OCR Error: {e}")
        return ""

def get_page_content(page_obj, use_ocr_if_needed=True, force_ocr=False):
    """
    Main function to get content from a page.
    Strategies:
    1. Extract text.
    2. If text is sufficient and not force_ocr, return it.
    3. If text is insufficient (needs_ocr) and use_ocr_if_needed is True, run OCR.
    4. If force_ocr is True, run OCR regardless of text.
    """
    text = extract_text_from_page(page_obj)

    if force_ocr:
        ocr_res = perform_ocr(page_obj)
        if not TESSERACT_AVAILABLE and not text:
             return "[OCR Necessário mas Tesseract não encontrado]"
        return ocr_res

    if use_ocr_if_needed and needs_ocr(text):
        ocr_text = perform_ocr(page_obj)
        if not TESSERACT_AVAILABLE:
            return text # Return whatever garbage we have

        # Append OCR text to extracted text (sometimes there's a mix)
        return text + "\n" + ocr_text

    return text
