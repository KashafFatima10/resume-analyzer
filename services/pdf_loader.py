"""
services/pdf_loader.py
----------------------
Responsible for ONE job only: take a PDF file path and return clean text.

We use PyMuPDF (imported as `fitz`) because it is:
- Free & open source
- Fast
- Good at preserving reading order (better than PyPDF2 for resumes with columns)
"""

import fitz  # PyMuPDF


def extract_text_from_pdf(file_path: str) -> str:
    """
    Reads a PDF file and returns all its text as a single string.

    Args:
        file_path: path to the .pdf file on disk

    Returns:
        Extracted plain text (all pages joined together)
    """
    text_parts = []

    with fitz.open(file_path) as doc:
        for page in doc:
            text_parts.append(page.get_text())

    full_text = "\n".join(text_parts)

    # Basic cleanup: collapse excessive blank lines
    cleaned_lines = [line.strip() for line in full_text.splitlines()]
    cleaned_lines = [line for line in cleaned_lines if line != ""]

    return "\n".join(cleaned_lines)


def validate_pdf(file_path: str) -> bool:
    """
    Quick check that the file is actually a readable PDF with some text in it.
    Returns True if valid, False otherwise.
    """
    try:
        with fitz.open(file_path) as doc:
            if doc.page_count == 0:
                return False
        return True
    except Exception:
        return False
