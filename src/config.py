"""
Central configuration for the RAG project.
Keeping all tunable values in one place makes the pipeline easy to adjust.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()  # reads variables from a .env file into the environment

# --- Paths -------------------------------------------------------------
ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
INDEX_DIR = ROOT_DIR / "index"
INDEX_DIR.mkdir(exist_ok=True)

FAISS_INDEX_PATH = INDEX_DIR / "faiss.index"
METADATA_PATH = INDEX_DIR / "metadata.json"

# --- Chunking ------------------------------------------------------------
CHUNK_SIZE = 500       # characters per chunk
CHUNK_OVERLAP = 80     # characters shared between consecutive chunks

# --- Embeddings ----------------------------------------------------------
# Runs locally, no API key required, ~80MB download on first run.
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"

# --- Retrieval -------------------------------------------------------------
TOP_K = 3               # how many chunks to retrieve per question

# --- Generation ------------------------------------------------------------
# Option A: OpenAI (paid, requires billing). Set OPENAI_API_KEY in .env.
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# Option B: Ollama (free, runs locally, no API key). Install from
# https://ollama.com, then run `ollama pull llama3.2` once.
# Used automatically if OPENAI_API_KEY is not set and Ollama is running.
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/chat")

# If neither is available/working, the pipeline falls back to showing the
# retrieved passages directly so the app still runs end to end.
