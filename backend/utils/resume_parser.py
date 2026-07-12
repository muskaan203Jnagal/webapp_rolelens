"""
Resume text extraction.

Security note: files are processed entirely in memory (BytesIO) and are never
written to disk or persisted. Once extract_text() returns, the caller drops
the reference and the bytes are garbage-collected.
"""
import io

from pypdf import PdfReader
from docx import Document

MAX_CHARS = 20000  # guard against pathologically large documents


def extract_text(file_storage, extension: str) -> str:
    extension = extension.lower()
    raw = file_storage.read()

    try:
        if extension == "pdf":
            return _extract_pdf(raw)
        elif extension == "docx":
            return _extract_docx(raw)
        elif extension == "txt":
            return raw.decode("utf-8", errors="ignore")[:MAX_CHARS]
        else:
            return ""
    except Exception:
        # Never leak parser internals to the client - caller returns a generic message.
        return ""


def _extract_pdf(raw: bytes) -> str:
    reader = PdfReader(io.BytesIO(raw))
    chunks = []
    for page in reader.pages[:15]:  # cap pages read, resumes are short
        chunks.append(page.extract_text() or "")
    return "\n".join(chunks)[:MAX_CHARS]


def _extract_docx(raw: bytes) -> str:
    doc = Document(io.BytesIO(raw))
    chunks = [p.text for p in doc.paragraphs]
    return "\n".join(chunks)[:MAX_CHARS]
