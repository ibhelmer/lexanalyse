# Copyright 2026 Ib Helmer Nielsen
# SPDX-License-Identifier: Apache-2.0
"""Extract text from local documents without executing their contents."""
import codecs
from pathlib import Path
from charset_normalizer import from_bytes
from bs4 import BeautifulSoup
from pypdf import PdfReader
from docx import Document

TEXT_SUFFIXES = {".txt", ".csv", ".md", ".log", ".json", ".xml", ".html", ".htm"}

def decode_text(data: bytes, encoding: str = "auto") -> tuple[str, str]:
    """Decode strictly; prefer BOMs and UTF-8 before statistical detection."""
    if encoding != "auto":
        return data.decode(encoding), encoding
    for bom, name in [(codecs.BOM_UTF32_LE, "utf-32"),
                      (codecs.BOM_UTF32_BE, "utf-32"),
                      (codecs.BOM_UTF8, "utf-8-sig"),
                      (codecs.BOM_UTF16_LE, "utf-16"),
                      (codecs.BOM_UTF16_BE, "utf-16")]:
        if data.startswith(bom):
            return data.decode(name), name
    # NUL bytes may indicate Unicode without a BOM.
    if b"\x00" not in data:
        if data.isascii():
            return data.decode("ascii"), "ascii"
        try:
            return data.decode("utf-8"), "utf-8"
        except UnicodeDecodeError:
            pass
    match = from_bytes(data).best()
    if match is None:
        raise ValueError("Encoding detection failed; specify --encoding.")
    return data.decode(match.encoding), match.encoding

def read_document(path: Path, encoding: str = "auto") -> tuple[str, str]:
    """Return extracted text and the encoding or extraction method."""
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        reader = PdfReader(path)
        if reader.is_encrypted:
            raise ValueError("Encrypted PDFs are not supported.")
        return "\n".join(page.extract_text() or "" for page in reader.pages), "PDF text"
    if suffix == ".docx":
        document = Document(path)
        parts = [p.text for p in document.paragraphs]
        for table in document.tables:
            parts.extend(cell.text for row in table.rows for cell in row.cells)
        return "\n".join(parts), "DOCX text"
    if suffix not in TEXT_SUFFIXES:
        raise ValueError(f"Unsupported file type: {suffix}")
    text, detected = decode_text(path.read_bytes(), encoding)
    if suffix in {".html", ".htm", ".xml"}:
        # Parse markup locally; never execute scripts or fetch remote resources.
        soup = BeautifulSoup(text, "xml" if suffix == ".xml" else "html.parser")
        if suffix != ".xml":
            for tag in soup(["script", "style", "noscript", "head", "template"]):
                tag.decompose()
        text = soup.get_text(separator=" ", strip=True)
    return text, detected
