import re
import dateparser
from datetime import datetime

def normalize_text(text):
    """
    Cleans up text: removes extra whitespace, lowers case.
    """
    if not text:
        return ""
    # Replace multiple spaces with single space
    text = re.sub(r'\s+', ' ', text)
    return text.strip().lower()

def parse_date_smart(text):
    """
    Attempts to parse a date from a string.
    Returns a datetime object or None.
    """
    if not text:
        return None

    # Check if text is already a datetime (e.g. from Excel)
    if isinstance(text, datetime):
        return text

    # Handle string
    text_str = str(text)

    # dateparser is very powerful
    date_obj = dateparser.parse(text_str, languages=['pt', 'en'])
    return date_obj

def parse_number_smart(text):
    """
    Attempts to parse a number (float) from a string, handling
    Brazilian (1.000,00) and US (1,000.00) formats.
    """
    if not text:
        return None

    if isinstance(text, (int, float)):
        return float(text)

    text_str = str(text).strip()

    # Remove currency symbols if present (R$, $, etc)
    text_str = re.sub(r'[R\$]', '', text_str).strip()

    # Heuristic:
    # If there is a ',' and it's the last separator, it's likely decimal (PT-BR)
    # If there is a '.' and it's the last separator, it's likely decimal (US)

    # Case 1: "1.234,56" -> Remove dots, replace comma with dot
    if ',' in text_str and '.' in text_str:
        if text_str.rfind(',') > text_str.rfind('.'):
             # PT-BR style
             text_str = text_str.replace('.', '').replace(',', '.')
        else:
             # US style: 1,234.56
             text_str = text_str.replace(',', '')

    # Case 2: Only comma "1234,56" -> Replace with dot
    elif ',' in text_str:
        text_str = text_str.replace(',', '.')

    # Case 3: Only dot "1234.56" -> Keep as is (assuming it's not a thousand separator if it's the only one, or standard float)
    # But wait, "1.000" could be 1000. Usually in float conversion, python handles 1000.00 but not 1.000 (if it means 1000)
    # This is tricky. Let's assume if it converts to float easily, good.

    try:
        return float(text_str)
    except ValueError:
        return None
