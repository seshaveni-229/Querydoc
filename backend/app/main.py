from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from pathlib import Path
import uuid
import shutil

from app.ai import ingest, chat

app = FastAPI(title="QueryDocs API")

UPLOAD_DIR = Path(__file__).resolve().parent.parent / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@app.post("/api/upload/")
async def upload_document(file: UploadFile = File(...)):
    """Accept a document, save to disk, and start ingestion. Returns a doc_id."""
    try:
        ext = Path(file.filename).suffix
        doc_id = uuid.uuid4().hex
        dest = UPLOAD_DIR / f"{doc_id}{ext}"
        with dest.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Ingest (synchronous for scaffold; in prod run in background/task queue)
        ingest.ingest_document(str(dest), doc_id=doc_id)

        return JSONResponse({"doc_id": doc_id, "status": "ingested"})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/chat/")
async def chat_with_document(payload: dict):
    """Payload: {"doc_id": "...", "question": "..."}
    Returns the model's answer. In production this should stream results.
    """
    doc_id = payload.get("doc_id")
    question = payload.get("question")
    if not doc_id or not question:
        raise HTTPException(status_code=400, detail="doc_id and question are required")

    answer = chat.answer_question(doc_id, question)
    return JSONResponse({"answer": answer})
