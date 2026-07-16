"""
Wraps a SentenceTransformer embedding model and a FAISS index so the rest
of the codebase can just call `add()`, `save()`, `load()`, and `search()`.
"""
import json
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

from . import config


class VectorStore:
    def __init__(self, model_name: str = config.EMBEDDING_MODEL_NAME):
        # Loaded once and reused for both indexing and querying, so the
        # same embedding space is used on both sides.
        self.model = SentenceTransformer(model_name)
        self.dimension = self.model.get_sentence_embedding_dimension()
        self.index = faiss.IndexFlatL2(self.dimension)
        self.metadata: list[dict] = []  # parallel list: metadata[i] <-> vector i

    def embed(self, texts: list[str]) -> np.ndarray:
        return self.model.encode(texts, show_progress_bar=False,
                                  convert_to_numpy=True).astype("float32")

    def add(self, records: list[dict]):
        """records: list of {"text": ..., "source": ..., "chunk_id": ...}"""
        vectors = self.embed([r["text"] for r in records])
        self.index.add(vectors)
        self.metadata.extend(records)

    def save(self, index_path=config.FAISS_INDEX_PATH,
              metadata_path=config.METADATA_PATH):
        faiss.write_index(self.index, str(index_path))
        with open(metadata_path, "w") as f:
            json.dump(self.metadata, f, indent=2)

    def load(self, index_path=config.FAISS_INDEX_PATH,
             metadata_path=config.METADATA_PATH):
        self.index = faiss.read_index(str(index_path))
        with open(metadata_path) as f:
            self.metadata = json.load(f)

    def search(self, query: str, top_k: int = config.TOP_K) -> list[dict]:
        """Return the top_k most similar chunks with a similarity score."""
        query_vec = self.embed([query])
        distances, indices = self.index.search(query_vec, top_k)

        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx == -1:
                continue
            record = dict(self.metadata[idx])
            # L2 distance -> a simple 0-1 similarity score for display purposes
            record["score"] = float(1 / (1 + dist))
            results.append(record)
        return results
