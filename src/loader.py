"""
Loads .pdf and .txt files from the data folder and splits them into
overlapping text chunks small enough to embed and retrieve accurately.
"""
from pathlib import Path
from pypdf import PdfReader

from . import config


def load_text_from_file(path: Path) -> str:
    """Read raw text out of a .pdf or .txt file."""
    if path.suffix.lower() == ".pdf":
        reader = PdfReader(str(path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    elif path.suffix.lower() == ".txt":
        return path.read_text(encoding="utf-8")
    else:
        raise ValueError(f"Unsupported file type: {path.suffix}")


def chunk_text(text: str, chunk_size: int = config.CHUNK_SIZE,
                overlap: int = config.CHUNK_OVERLAP) -> list[str]:
    """
    Split text into overlapping chunks.
    Overlap keeps context from being cut off at a chunk boundary, so a
    sentence that starts near the end of one chunk isn't lost.
    """
    text = " ".join(text.split())  # normalize whitespace
    if len(text) <= chunk_size:
        return [text] if text else []

    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap  # step back so chunks overlap
    return chunks


def load_and_chunk_documents(data_dir: Path = config.DATA_DIR) -> list[dict]:
    """
    Walk the data directory, load every supported file, and return a flat
    list of chunk records: {"text": ..., "source": ..., "chunk_id": ...}
    """
    records = []
    files = sorted([p for p in data_dir.iterdir()
                     if p.suffix.lower() in (".pdf", ".txt")])

    if not files:
        raise FileNotFoundError(
            f"No .pdf or .txt files found in {data_dir}. Add some documents first."
        )

    for path in files:
        text = load_text_from_file(path)
        chunks = chunk_text(text)
        for i, chunk in enumerate(chunks):
            records.append({
                "text": chunk,
                "source": path.name,
                "chunk_id": i,
            })
        print(f"loaded {path.name}: {len(chunks)} chunks")

    return records
