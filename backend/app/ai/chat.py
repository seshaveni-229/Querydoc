"""Simple chat/retrieval functions.

This module loads the local JSON index created by `ingest.py`, performs a
very simple retrieval (keyword overlap), and then calls an LLM function.

Replace `call_llm` with a real LLM client (Gemini/OpenAI/Local) and replace the
retriever with vector similarity using embeddings + FAISS/Chroma.
"""
from pathlib import Path
import json
import re
from collections import Counter

STORE_DIR = Path(__file__).resolve().parent.parent / "store"


def _load_index(doc_id: str):
    p = STORE_DIR / f"{doc_id}.json"
    if not p.exists():
        raise FileNotFoundError("document index not found; run /api/upload/ first")
    return json.loads(p.read_text(encoding="utf8"))


def _score_chunk(query: str, chunk_text: str) -> int:
    # naive scoring: count overlapping words
    q_tokens = re.findall(r"\w+", query.lower())
    c_tokens = re.findall(r"\w+", chunk_text.lower())
    c_count = Counter(c_tokens)
    score = sum(c_count[t] for t in q_tokens)
    return score


def _retrieve(doc_id: str, question: str, top_k: int = 3):
    idx = _load_index(doc_id)
    scored = []
    for c in idx.get("chunks", []):
        s = _score_chunk(question, c.get("text", ""))
        scored.append((s, c))
    scored.sort(key=lambda x: x[0], reverse=True)
    best = [c for s, c in scored[:top_k] if s > 0]
    return best


def call_llm(prompt: str) -> str:
    """Call an LLM to answer the prompt.

    This is a scaffold. Try to import a real client (e.g., google-ai or openai)
    and call it. If not available, return a placeholder.
    """
    # Prefer HuggingFace Inference if token and client are available
    try:
        from app.ai.hf_client import hf_generate
        try:
            return hf_generate(prompt)
        except Exception:
            # If HF exists but fails, fall back to other options
            pass
    except Exception:
        # hf_client not available, continue to other fallbacks
        pass

    try:
        # Try Google/Gemini placeholder if available
        from google import ai  # type: ignore
        return "(LLM result placeholder - integrate Gemini / OpenAI here)"
    except Exception:
        # Final fallback: scaffolded short context preview
        return """This is a scaffolded answer. Relevant context:\n""" + prompt[:200]


def answer_question(doc_id: str, question: str) -> str:
    retrieved = _retrieve(doc_id, question, top_k=4)
    if not retrieved:
        return "No relevant information found in the document."

    context = "\n\n".join([c.get("text", "") for c in retrieved])
    prompt = f"Using the following context:\n{context}\n\nAnswer the question: {question}\nProvide concise answer and cite sources by chunk id."

    answer = call_llm(prompt)
    # For the scaffold we append the chunk ids used
    used_ids = ", ".join([c.get("id") for c in retrieved])
    return f"{answer}\n\n---\nUsed chunks: {used_ids}"
