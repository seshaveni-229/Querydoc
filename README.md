QueryDocs — AI-Powered Document Analysis (RAG) ⚡

This repository is a starter scaffold for "QueryDocs": a Retrieval-Augmented Generation (RAG) app that lets users upload documents (PDF, .txt, .md) and chat with them.

What you get in this scaffold:
- A simple FastAPI backend with endpoints for file upload and chat (stubs that fall back to a local retriever if LangChain/FAISS aren't installed).
- An `ai/` service layer that shows where to plug LangChain, embeddings, and a vector DB (FAISS/ChromaDB).
- An updated `project_plan.md` capturing the QueryDocs idea and tech choices.
- Minimal frontend notes to bootstrap a React app.

This is intended as a foundation you can extend for interviews or a portfolio — integrate a proper LLM (Gemini via Google AI SDK, OpenAI, or a local model), a persistent vector store, authentication, and streaming responses.

Quick start (dev; Windows PowerShell):

1. Backend virtualenv

```powershell
cd d:/projects/querydoc/backend
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

2. Frontend: see `frontend/README.md` for recommended setup (Vite + React).

Notes:
- The AI code contains clear TODOs where you should wire LangChain/Chroma/FAISS and your LLM provider keys.
- This scaffold aims to be safe to run even if AI libraries aren't installed; it will return placeholder responses until you wire real models.

Enjoy — build something impressive! 🚀
