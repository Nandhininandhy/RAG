"""
The actual retrieval-augmented generation logic:
  1. retrieve()  - embed the question, search the vector store
  2. build_prompt() - stuff the retrieved chunks into a prompt template
  3. generate()  - call an LLM (or fall back to an extractive answer)
  4. answer()    - glue the three steps together
"""
from . import config
from .vector_store import VectorStore

PROMPT_TEMPLATE = """You are a helpful assistant. Answer the question using ONLY the context below.
If the answer isn't in the context, say you don't have that information.

Context:
{context}

Question: {question}

Answer:"""


def retrieve(store: VectorStore, question: str, top_k: int = config.TOP_K) -> list[dict]:
    return store.search(question, top_k=top_k)


def build_prompt(question: str, chunks: list[dict]) -> str:
    context = "\n\n".join(
        f"[{c['source']} #{c['chunk_id']}]\n{c['text']}" for c in chunks
    )
    return PROMPT_TEMPLATE.format(context=context, question=question)


def generate_openai(prompt: str) -> str | None:
    """Calls OpenAI. Returns None (instead of raising) on any failure."""
    if not config.OPENAI_API_KEY:
        return None

    from openai import (OpenAI, APITimeoutError, AuthenticationError,
                         APIConnectionError, RateLimitError)

    client = OpenAI(api_key=config.OPENAI_API_KEY, timeout=20.0, max_retries=1)
    try:
        response = client.chat.completions.create(
            model=config.OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
        )
        return response.choices[0].message.content.strip()
    except AuthenticationError:
        print("[OpenAI error] Your API key was rejected. Double check OPENAI_API_KEY in .env.")
        return None
    except RateLimitError as e:
        if "insufficient_quota" in str(e):
            print("[OpenAI error] No billing credit available (insufficient_quota). "
                  "Add credit at https://platform.openai.com/settings/organization/billing/overview")
        else:
            print("[OpenAI error] Rate limited. Waiting won't help mid-run; try again shortly.")
        return None
    except (APITimeoutError, APIConnectionError) as e:
        print(f"[OpenAI error] Could not reach api.openai.com ({type(e).__name__}).")
        return None


def generate_ollama(prompt: str) -> str | None:
    """
    Calls a locally running Ollama server. Free, no API key, works offline.
    Install from https://ollama.com, then run once in a terminal:
        ollama pull llama3.2
    Ollama must be running (it starts automatically after install, or run
    `ollama serve`) for this to work.
    Returns None if Ollama isn't running or the call fails, so the caller
    can fall back to the extractive answer.
    """
    import requests
    try:
        response = requests.post(
            config.OLLAMA_URL,
            json={
                "model": config.OLLAMA_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "stream": False,
            },
            timeout=60,
        )
        response.raise_for_status()
        return response.json()["message"]["content"].strip()
    except requests.exceptions.ConnectionError:
        print(f"[Ollama] Not reachable at {config.OLLAMA_URL}. "
              "Is Ollama installed and running? (https://ollama.com)")
        return None
    except requests.exceptions.HTTPError as e:
        print(f"[Ollama error] {e}. Did you run `ollama pull {config.OLLAMA_MODEL}`?")
        return None
    except Exception as e:
        print(f"[Ollama error] {type(e).__name__}: {e}")
        return None


def generate(prompt: str) -> str | None:
    """
    Tries OpenAI first (if a key is set), then Ollama (if running locally),
    then gives up and returns None so the caller uses the extractive
    fallback. This means the project works whether you have a paid API
    key, a free local Ollama install, or neither.
    """
    if config.OPENAI_API_KEY:
        result = generate_openai(prompt)
        if result is not None:
            return result

    result = generate_ollama(prompt)
    if result is not None:
        return result

    return None


def fallback_answer(chunks: list[dict]) -> str:
    """No LLM available (OpenAI unset/failed, Ollama not running): just surface the retrieved text."""
    if not chunks:
        return "I couldn't find anything relevant in the knowledge base."
    lines = ["(No LLM available - showing retrieved context directly. "
              "Install Ollama for free local generated answers: https://ollama.com)\n"]
    for c in chunks:
        lines.append(f"From {c['source']}: {c['text']}")
    return "\n\n".join(lines)


def answer(store: VectorStore, question: str, top_k: int = config.TOP_K) -> dict:
    chunks = retrieve(store, question, top_k=top_k)
    prompt = build_prompt(question, chunks)
    generated = generate(prompt)
    final_answer = generated if generated is not None else fallback_answer(chunks)

    return {
        "question": question,
        "answer": final_answer,
        "sources": [{"source": c["source"], "chunk_id": c["chunk_id"], "score": round(c["score"], 3)}
                    for c in chunks],
    }
