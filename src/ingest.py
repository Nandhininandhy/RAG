"""
Run this once (and again any time you change the documents in data/) to
build the FAISS index.

Usage:
    python -m src.ingest
"""
from . import config
from .loader import load_and_chunk_documents
from .vector_store import VectorStore


def main():
    print(f"Loading documents from {config.DATA_DIR} ...")
    records = load_and_chunk_documents()
    print(f"Total chunks: {len(records)}")

    print(f"Embedding chunks with '{config.EMBEDDING_MODEL_NAME}' ...")
    store = VectorStore()
    store.add(records)

    store.save()
    print(f"Saved FAISS index to {config.FAISS_INDEX_PATH}")
    print(f"Saved metadata to {config.METADATA_PATH}")
    print("Ingestion complete. You can now run: python -m src.cli")


if __name__ == "__main__":
    main()
