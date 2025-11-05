from pydantic import BaseModel


class UploadResponse(BaseModel):
    doc_id: str
    status: str


class ChatRequest(BaseModel):
    doc_id: str
    question: str


class ChatResponse(BaseModel):
    answer: str
