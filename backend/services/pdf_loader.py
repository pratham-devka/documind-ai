import fitz  # PyMuPDF's import name is "fitz"


def extract_pages(pdf_bytes: bytes) -> list[dict]:
    """Read a PDF and return [{"page": 1, "text": "..."}, ...] (only pages that contain text)."""
    try:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    except Exception:
        raise ValueError("Could not read this file. Is it a valid PDF?")

    if doc.needs_pass:
        doc.close()
        raise ValueError("This PDF is password-protected.")

    pages = []
    for index, page in enumerate(doc):
        # get_text() returns the page text; split/join cleans up extra spaces and line breaks
        text = " ".join(page.get_text().split())
        if text:
            pages.append({"page": index + 1, "text": text})  # page numbers start at 1
    doc.close()

    if not pages:
        raise ValueError("No text found. This may be a scanned PDF (images only).")
    return pages