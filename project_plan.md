# QueryDocs — Project Plan (adapted from TaskFlow)

Project Idea: QueryDocs (AI-Powered Document Analysis)

Project Overview
----------------
QueryDocs is a secure web app where users upload documents (PDF, .txt, .md) and "chat" with them. Under the hood it's a Retrieval-Augmented Generation (RAG) system: documents are chunked, embedded, stored in a vector DB, and served as context to a large language model (LLM) to answer user queries.

Purpose
-------
Provide a private, user-controlled tool to analyze and extract insights from long documents: contracts, reports, research papers, lecture notes, etc. Emphasize privacy (user docs never leave their storage unless they choose), transparency (show sources for answers), and performance.

Technology Stack
----------------
Backend:
- Python 3.10+
- FastAPI (lightweight HTTP API) — or Django if you prefer a heavier framework.
- LangChain or LlamaIndex (integration glue)
- Vector DB: FAISS (in-memory) or ChromaDB (persistent)
- LLM: Gemini via Google AI SDK (recommended) or OpenAI / local LLMs
- PDF/Text libs: PyPDF2, python-docx, textract (optional)

Frontend:
- React + Vite
- react-dropzone for uploads
- react-pdf for display
- A chat UI (simple stateful component) with streaming support

Architecture (Two flows)
-----------------------
1) Document Upload (Ingestion)
- React uploads file to /api/upload/
- Backend reads document, extracts text, splits into chunks (e.g., 500 tokens), computes embeddings, and stores vectors + metadata in FAISS/Chroma
- Respond 200 OK with a doc_id

2) Chat (Retrieval + Generation)
- User asks question in frontend, send to /api/chat/ with doc_id
- Backend embeds question, retrieves top-k chunks from vector DB
- Construct prompt including retrieved chunks and the user question
- Send prompt to LLM (Gemini) and stream the response back to frontend

Security and Privacy
--------------------
- Authenticate users (JWT or session-based). Store vector DB per-user or encrypted.
- Do not keep user documents beyond retention policy (option to delete).
- Provide visibility: show which chunks were used to answer the query (source references).

Development Timeline (phases)
----------------------------
Phase 1: Project setup, repos, README, environment
Phase 2: User auth, basic file upload, and PDF viewer
Phase 3: Core AI pipeline (ingestion): chunking, embeddings, vector DB
Phase 4: Chat UI and retrieval pipeline, LLM integration and streaming
Phase 5: Deployment, scaling, monitoring, and privacy audits

Milestones and Deliverables
---------------------------
- Working ingest pipeline with FAISS and a sample document
- Chat UI that answers queries from an uploaded document (with sources)
- Tests for ingestion and retrieval
- Deployment instructions (Docker/GCP)

Extensions (post-MVP)
---------------------
- Multi-document conversational context and memory
- Summarization, Q/A, timeline extraction, clause highlighting
- Role-based editing and team-shared document stores

Success Criteria
----------------
- A user can upload a document and get useful, correct answers to queries derived from that document.
- Responses cite the exact chunks or pages used.
- The system runs locally or on a cloud VM and can be demoed in interviews.
