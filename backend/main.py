from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

import config
from services import rag_pipeline, vector_store

app = FastAPI(title="DocuMind AI", version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.FRONTEND_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Turn our friendly RagError into a clean JSON response: {"detail": "message"}
@app.exception_handler(rag_pipeline.RagError)
def rag_error_handler(request, exc):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=1000)


@app.get("/health")
def health():
    """Simple check that the backend is alive and configured."""
    return {
        "status": "ok",
        "app": "DocuMind AI",
        "groq_api_key_set": bool(config.GROQ_API_KEY),
        "groq_model_set": bool(config.GROQ_MODEL),
        "chunks_stored": vector_store.count_chunks(),
    }


@app.get("/documents")
def get_documents():
    return {"documents": vector_store.list_documents()}


@app.post("/upload")
def upload(file: UploadFile = File(...)):
    filename = file.filename or ""
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed.")

    data = file.file.read()
    if not data:
        raise HTTPException(status_code=400, detail="The file is empty.")
    if len(data) > config.MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(status_code=413, detail=f"File too large. Maximum is {config.MAX_UPLOAD_MB} MB.")
    if not data.startswith(b"%PDF"):
        raise HTTPException(status_code=400, detail="This file is not a valid PDF.")
    if any(d["filename"] == filename for d in vector_store.list_documents()):
        raise HTTPException(status_code=409, detail=f"'{filename}' is already uploaded. Delete it first to re-upload.")

    result = rag_pipeline.ingest_pdf(filename, data)
    return {"status": "uploaded", **result}


@app.post("/chat")
def chat(body: ChatRequest):
    question = body.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
    return rag_pipeline.answer_question(question)


@app.delete("/documents/{document_id}")
def delete_document(document_id: str):
    removed = vector_store.delete_document(document_id)
    if removed == 0:
        raise HTTPException(status_code=404, detail="Document not found.")
    return {"status": "deleted", "document_id": document_id, "chunks_removed": removed}