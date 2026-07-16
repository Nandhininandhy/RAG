"""
Interactive command line chat over your documents.

Usage:
    python -m src.cli
"""
from . import config
from .vector_store import VectorStore
from .rag_pipeline import answer


def main():
    if not config.FAISS_INDEX_PATH.exists():
        print("No index found. Run `python -m src.ingest` first.")
        return

    print("Loading index ...")
    store = VectorStore()
    store.load()

    print("\nRAG demo ready. Ask a question about the documents in data/.")
    print("Type 'exit' to quit.\n")

    while True:
        question = input("You: ").strip()
        if question.lower() in ("exit", "quit"):
            break
        if not question:
            continue

        result = answer(store, question)
        print(f"\nAssistant: {result['answer']}\n")
        print("Sources:")
        for s in result["sources"]:
            print(f"  - {s['source']} (chunk {s['chunk_id']}, score {s['score']})")
        print()


if __name__ == "__main__":
    main()
