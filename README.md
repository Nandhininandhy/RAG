# RAG demo project

A minimal, fully working Retrieval-Augmented Generation (RAG) pipeline you can
run locally in VS Code with Python. It reads PDF/text documents, chunks and
embeds them, stores the embeddings in a FAISS vector index, and answers
questions by retrieving relevant chunks and feeding them to an LLM.

It works out of the box even without an API key: without `OPENAI_API_KEY` set,
the "generation" step falls back to displaying the retrieved passages
directly, so you can test retrieval before wiring up an LLM.

## How it fits together

```
data/*.pdf, *.txt          your documents
     |
     v
src/loader.py               extract text, split into overlapping chunks
     |
     v
src/vector_store.py          embed chunks (sentence-transformers) -> FAISS index
     |
     v
index/                      saved index + metadata on disk
     |
     v
src/rag_pipeline.py          embed question -> retrieve top-k chunks -> build
                             prompt -> call LLM (or fallback) -> answer
     |
     v
src/cli.py  or  app.py       interfaces to actually ask questions
```

## Project structure

```
rag_project/
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
├── app.py                    Streamlit web UI (optional)
├── mcp_server.py              MCP server for Claude Desktop integration (optional)
├── data/                     put your source documents here
│   ├── company_handbook.pdf
│   ├── product_faq.pdf
│   ├── hr_benefits_guide.pdf
│   └── _generate_sample_pdfs.py   (script that made the sample PDFs)
├── index/                    generated automatically by ingest.py
└── src/
    ├── __init__.py
    ├── config.py              paths, model names, chunk size, etc.
    ├── loader.py               PDF/TXT loading + chunking
    ├── vector_store.py         embeddings + FAISS wrapper
    ├── ingest.py               builds the index (run once)
    ├── rag_pipeline.py         retrieval + prompt + generation logic
    └── cli.py                  interactive terminal chat
```

## Step 1 - Install prerequisites

You need:
- **Python 3.10+** installed
- **VS Code** with the Python extension (`ms-python.python`) installed
- **VS Code Terminal** (View -> Terminal, or `` Ctrl+` ``)

## Step 2 - Open the project in VS Code

1. Unzip/place the `rag_project` folder wherever you keep code.
2. In VS Code: File -> Open Folder... -> select `rag_project`.
3. Open the integrated terminal (`` Ctrl+` `` on Windows/Linux, `` Cmd+` `` on Mac).

## Step 3 - Create and activate a virtual environment

```bash
# from inside rag_project/
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

In VS Code, once the venv is created, click the Python version in the bottom
status bar and select the `venv` interpreter so IntelliSense and the
terminal both use it.

## Step 4 - Install dependencies

```bash
pip install -r requirements.txt
```

The first run of the embedding model will download `all-MiniLM-L6-v2`
(~80 MB) from Hugging Face automatically - this only happens once.

## Step 5 - Set up generation: free (Ollama) or paid (OpenAI)

You need one LLM option so the project can generate real answers instead of
just showing raw retrieved text. **Ollama is free and recommended** if you
don't want to pay for an API.

**Option A - Ollama (free, runs on your computer, no API key, no billing)**

1. Download and install from https://ollama.com (Windows/Mac/Linux)
2. Open a terminal and pull a model once:
   ```bash
   ollama pull llama3.2
   ```
   (about 2 GB download; other options: `llama3.2:1b` for a smaller/faster
   model on lower-end hardware, or `mistral`)
3. Leave `OPENAI_API_KEY` blank in `.env` (or don't create `.env` at all).
   Ollama runs its own background server automatically after install, so
   nothing else to start.

That's it - the project auto-detects Ollama and uses it when no OpenAI key
is set.

**Option B - OpenAI (paid, requires billing on platform.openai.com)**

```bash
cp .env.example .env       # macOS/Linux
copy .env.example .env     # Windows
```
Then open `.env` and set `OPENAI_API_KEY=sk-...`. Requires adding billing
credit at https://platform.openai.com/settings/organization/billing/overview
(this is separate from any ChatGPT subscription).

**Neither set up?** The project still runs - `generate()` returns `None`
and `fallback_answer()` shows you the retrieved chunks directly, so you can
verify retrieval quality first.

## Step 6 - Add your documents

Sample PDFs are already in `data/` so you can try things immediately. To use
your own documents, drop `.pdf` or `.txt` files into `data/` (any filenames).
Remove the samples if you don't want them included.

## Step 7 - Build the vector index (ingestion)

```bash
python -m src.ingest
```

This loads every file in `data/`, splits it into ~500-character overlapping
chunks, embeds each chunk, and saves a FAISS index plus a metadata file into
`index/`. Re-run this command any time you add, remove, or edit documents.

Expected output looks like:
```
Loading documents from .../data ...
loaded company_handbook.pdf: 4 chunks
loaded hr_benefits_guide.pdf: 3 chunks
loaded product_faq.pdf: 4 chunks
Total chunks: 11
Embedding chunks with 'all-MiniLM-L6-v2' ...
Saved FAISS index to .../index/faiss.index
Saved metadata to .../index/metadata.json
Ingestion complete. You can now run: python -m src.cli
```

## Step 8 - Ask questions

**Option A - terminal chat:**
```bash
python -m src.cli
```
```
You: How many vacation days do I get?
Assistant: Full-time employees accrue 20 days of paid time off per year...
Sources:
  - company_handbook.pdf (chunk 2, score 0.842)
```

**Option B - web UI:**
```bash
streamlit run app.py
```
This opens a browser tab with a text box, an answer, and the source chunks
used, at `http://localhost:8501`.

## How each part works

- **Chunking** (`loader.py`): documents are split into ~500-character pieces
  with 80 characters of overlap so that ideas spanning a chunk boundary
  aren't lost. Chunk size is a tradeoff - too big and irrelevant text dilutes
  the embedding; too small and you lose context.
- **Embeddings** (`vector_store.py`): each chunk is converted into a 384-
  dimensional vector using the `all-MiniLM-L6-v2` sentence-transformer model,
  which runs locally on CPU with no API key needed.
- **Vector search** (`vector_store.py`): FAISS's `IndexFlatL2` stores all
  vectors and does an exact nearest-neighbor search by Euclidean distance -
  simple and accurate for small-to-medium document sets.
- **Retrieval** (`rag_pipeline.py`): the question is embedded with the same
  model, and the `TOP_K` (default 3) most similar chunks are pulled back.
- **Prompting** (`rag_pipeline.py`): retrieved chunks are inserted into a
  template instructing the model to answer only from that context, which
  reduces hallucination and keeps answers grounded and citable.
- **Generation** (`rag_pipeline.py`): if `OPENAI_API_KEY` is set, the prompt
  is sent to the OpenAI chat completions API. Otherwise, the retrieved
  chunks are shown as-is so you can still see what the pipeline found.

## Customizing

| Want to... | Change |
|---|---|
| Use a different LLM provider (Anthropic, local Ollama, etc.) | Edit `generate()` in `src/rag_pipeline.py` |
| Retrieve more/fewer chunks | `TOP_K` in `src/config.py` |
| Bigger/smaller chunks | `CHUNK_SIZE` / `CHUNK_OVERLAP` in `src/config.py` |
| Different embedding model | `EMBEDDING_MODEL_NAME` in `src/config.py` |
| Support more file types (.docx, .md) | Add a branch in `load_text_from_file()` in `src/loader.py` |

## Step 9 - Connect this project to Claude Desktop via MCP

This turns your RAG project into a tool Claude Desktop can call directly.
Once set up, you ask questions in Claude Desktop's normal chat window, and
Claude automatically calls `mcp_server.py` in the background to answer from
your documents.

### How it works

```
You (in Claude Desktop chat)
        |
        v
Claude decides your question needs the local documents
        |
        v
Claude Desktop launches mcp_server.py as a background subprocess (stdio)
        |
        v
mcp_server.py -> loads your FAISS index -> runs the same retrieval +
                 generation pipeline as src/cli.py -> returns the answer
        |
        v
Answer appears back in your Claude Desktop chat, with sources
```

Claude Desktop starts/stops this server automatically -- you don't run it
manually, and it doesn't need to be running in a separate terminal.

### Setup

1. Install the MCP SDK (already in `requirements.txt`, but if you installed
   before this was added):
   ```bash
   pip install "mcp[cli]"
   ```

2. Make sure you've already run `python -m src.ingest` at least once, so
   `index/faiss.index` exists.

3. Find the full path to your venv's Python executable, since Claude
   Desktop launches this script directly (it doesn't activate your venv):
   - Windows: `C:\path\to\rag_project\venv\Scripts\python.exe`
   - macOS/Linux: `/path/to/rag_project/venv/bin/python`

4. Open Claude Desktop -> click your name/menu -> **Settings > Developer >
   Edit Config**. This opens (or creates) `claude_desktop_config.json`:
   - Windows: `%APPDATA%\Claude\claude_desktop_config.json`
   - macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`

5. Add an entry for this server (adjust paths to match your machine):
   ```json
   {
     "mcpServers": {
       "rag-documents": {
         "command": "C:\\Users\\NANDHINI\\OneDrive\\Desktop\\RAG_PROJECT\\rag\\venv\\Scripts\\python.exe",
         "args": ["C:\\Users\\NANDHINI\\OneDrive\\Desktop\\RAG_PROJECT\\rag\\mcp_server.py"]
       }
     }
   }
   ```
   If you already have other servers listed under `mcpServers`, just add
   `"rag-documents"` as another entry alongside them -- don't replace the
   whole file.

6. **Fully quit** Claude Desktop (not just close the window) and reopen it.

7. Start a new chat. Click the tools/hammer icon near the message box (or
   the "+" -> Connectors) to confirm `rag-documents` is listed with its
   tools (`ask_documents`, `list_documents`).

8. Just ask a normal question:
   > How many vacation days do I get?

   Claude will call `ask_documents` automatically and answer using your
   local documents, citing sources.

### Troubleshooting

- **Server doesn't appear** - double-check the JSON is valid (no trailing
  commas), and that both paths in `command`/`args` actually exist. On
  Windows, paths need double backslashes (`\\`) in JSON.
- **"No index found" error** - run `python -m src.ingest` in a terminal
  first, then restart Claude Desktop.
- **Still stuck** - check the logs: Windows `%APPDATA%\Claude\logs`, macOS
  `~/Library/Logs/Claude`. Look for a file named like
  `mcp-server-rag-documents.log`.
## Troubleshooting

- **`ModuleNotFoundError`** - make sure your venv is activated and you ran
  `pip install -r requirements.txt` inside it.
- **`No index found`** - run `python -m src.ingest` before `src.cli` or
  `app.py`.
- **Slow first run** - the embedding model downloads once (~80 MB) and is
  cached afterward in `~/.cache/huggingface`.
- **Answers seem generic/wrong** - check the printed "Sources" - if the
  wrong chunks are being retrieved, try increasing `TOP_K`, reducing
  `CHUNK_SIZE`, or adding more specific source documents.

## Next steps to extend this project

- Swap `IndexFlatL2` for `IndexIVFFlat` or a hosted vector DB (Pinecone,
  Qdrant, Chroma) once your document set grows large.
- Add re-ranking of retrieved chunks with a cross-encoder for higher
  precision.
- Add conversation memory so follow-up questions retain context.
- Add a `sources.json` citation view in the Streamlit UI linking back to the
  original PDF page.
