"""Document ingestion helpers.

This file contains a minimal ingestion implementation that will work as a scaffold
even when LangChain / embeddings are not installed. Replace the simple local
retriever with a proper vector store + embeddings (LangChain + FAISS/Chroma) in
production.
"""
from pathlib import Path
import json
import re

STORAGE_DIR = Path(__file__).resolve().parent.parent / "store"
STORAGE_DIR.mkdir(parents=True, exist_ok=True)


def _extract_text_from_pdf(path: str) -> str:
    try:
        from PyPDF2 import PdfReader
    except Exception:
        # If PyPDF2 is not installed, fallback: return empty string
        return ""

    reader = PdfReader(path)
    texts = []
    for p in reader.pages:
        texts.append(p.extract_text() or "")
    return "\n\n".join(texts)


def _simple_chunk(text: str, chunk_size: int = 1000):
    # naive chunk by characters with sentence boundary trimming
    text = re.sub(r"\s+", " ", text).strip()
    for i in range(0, len(text), chunk_size):
        yield text[i : i + chunk_size]


def ingest_document(path: str, doc_id: str = None):
    """Ingest a document and write a simple local 'index' with chunks.

    In a real system this is where you'd:
    - load the doc (PyPDF2, python-docx, textract)
    - split into semantic chunks
    - create embeddings for each chunk
    - store vectors+metadata into FAISS or ChromaDB
    """
    doc_id = doc_id or Path(path).stem
    out_path = STORAGE_DIR / f"{doc_id}.json"

    # Try PDF first, then plain text fallback
    text = _extract_text_from_pdf(path)
    if not text:
        # fallback - try reading as text
        try:
            text = Path(path).read_text(encoding="utf8")
        except Exception:
            text = ""

    chunks = []
    for i, c in enumerate(_simple_chunk(text, chunk_size=1500)):
        chunks.append({"id": f"{doc_id}-{i}", "text": c})

    # Save the simple index
    with out_path.open("w", encoding="utf8") as f:
        json.dump({"doc_id": doc_id, "chunks": chunks}, f, ensure_ascii=False, indent=2)

    return True
