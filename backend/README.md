# Backend README

This backend uses FastAPI and provides two main endpoints:

- POST /api/upload/ — multipart file upload. Saves file to `uploads/` and ingests it into a simple JSON index.
- POST /api/chat/ — JSON body {"doc_id":"...","question":"..."}. Returns an answer string.

This is a scaffold. To turn this into a production-ready RAG system:

1. Install the optional AI dependencies in `requirements.txt` and wire an embeddings model (sentence-transformers) and a vector DB (FAISS or ChromaDB).
2. Replace the naive `_retrieve` with a proper vector similarity search.
3. Replace `call_llm` with a client for Gemini or another LLM and implement streaming.
4. Add authentication, per-user stores, and delete/retention policies.

Running locally (PowerShell):

```powershell
cd d:/projects/querydoc/backend
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
