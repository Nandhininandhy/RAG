"""
Optional web UI for the RAG project, built with Streamlit.

Usage:
    streamlit run app.py

Make sure you've run `python -m src.ingest` at least once before starting this.
"""
import streamlit as st
from src import config
from src.vector_store import VectorStore
from src.rag_pipeline import answer

st.set_page_config(page_title="RAG demo", page_icon=None)
st.title("RAG demo")
st.caption("Ask a question about the documents in the data/ folder.")


@st.cache_resource
def get_store():
    store = VectorStore()
    store.load()
    return store


if not config.FAISS_INDEX_PATH.exists():
    st.warning("No index found yet. Run `python -m src.ingest` in your terminal first, then reload this page.")
    st.stop()

store = get_store()

question = st.text_input("Your question")

if question:
    with st.spinner("Retrieving and generating..."):
        result = answer(store, question)

    st.subheader("Answer")
    st.write(result["answer"])

    st.subheader("Sources")
    for s in result["sources"]:
        st.write(f"- {s['source']} (chunk {s['chunk_id']}, similarity score {s['score']})")
