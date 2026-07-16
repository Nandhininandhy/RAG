"""
MCP server that exposes the local RAG project as a tool for Claude Desktop.

Once this is registered in Claude Desktop's config (see README's MCP
section), you can just ask questions in the normal Claude Desktop chat --
e.g. "How many vacation days do I get?" -- and Claude will call this
server's `ask_documents` tool automatically, which runs retrieval against
your local documents and returns an answer.

This does NOT need `python -m src.cli` or `streamlit run app.py` running --
Claude Desktop starts this script itself as a subprocess.

Requires: pip install "mcp[cli]"
"""
from mcp.server.fastmcp import FastMCP

from src import config
from src.vector_store import VectorStore
from src.rag_pipeline import answer as rag_answer

mcp = FastMCP("rag-documents")

_store: VectorStore | None = None


def get_store() -> VectorStore:
    """Load the FAISS index once and reuse it across tool calls."""
    global _store
    if _store is None:
        if not config.FAISS_INDEX_PATH.exists():
            raise RuntimeError(
                "No index found. Run `python -m src.ingest` in the project "
                "folder first, then restart Claude Desktop."
            )
        _store = VectorStore()
        _store.load()
    return _store


@mcp.tool()
def ask_documents(question: str) -> str:
    """
    Answer a question using the local company document knowledge base
    (employee directory, vendor list, company handbook, benefits guide,
    onboarding checklist, etc.) via retrieval-augmented generation.

    Use this tool whenever the user asks about company policies, specific
    employees, vendors, contracts, benefits, PTO, IT assets, or anything
    else that could be answered from locally stored documents rather than
    general knowledge.
    """
    store = get_store()
    result = rag_answer(store, question)

    sources = "\n".join(
        f"- {s['source']} (chunk {s['chunk_id']}, similarity {s['score']})"
        for s in result["sources"]
    )
    return f"{result['answer']}\n\nSources:\n{sources}"


@mcp.tool()
def list_documents() -> str:
    """List every source document currently indexed in the knowledge base."""
    store = get_store()
    names = sorted({m["source"] for m in store.metadata})
    return "\n".join(names) if names else "No documents indexed yet."


if __name__ == "__main__":
    mcp.run(transport="stdio")
