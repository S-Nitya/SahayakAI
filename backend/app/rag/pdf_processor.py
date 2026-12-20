import pymupdf
from threading import Lock

pdf_lock = Lock()


def extract(data: bytes):
    if not data.startswith(b"%PDF-"):
        raise ValueError("Only valid PDF files are accepted.")
    pages = []
    try:
        with pdf_lock, pymupdf.open(stream=data, filetype="pdf") as doc:
            if doc.needs_pass or not 1 <= len(doc) <= 100:
                raise ValueError("Use an unlocked PDF of 1–100 pages.")
            size = 0
            for i, page in enumerate(doc, 1):
                text = page.get_text(sort=True).strip()
                size += len(text)
                if size > 300000:
                    raise ValueError("Document exceeds 300,000 characters.")
                if text:
                    pages.append((i, text))
            count = len(doc)
    except (RuntimeError, pymupdf.FileDataError) as exc:
        raise ValueError("Cannot read this PDF.") from exc
    if not pages:
        raise ValueError("No selectable text. Run OCR first.")
    return count, pages
