from app.rag import retrieve_documents, build_context
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from pathlib import Path
from fastapi.responses import FileResponse

from app.medgemma import (
    check_model,
    generate_response
)

app = FastAPI(
    title="MedGemma Healthcare AI API",
    description="Educational AI application powered by MedGemma.",
    version="1.0.0"
)


class ChatRequest(BaseModel):
    question: str = Field(
        min_length=3,
        max_length=6000
    )

ROOT = Path(__file__).resolve().parent.parent

@app.get("/ui", include_in_schema=False)
def frontend():
    return FileResponse(ROOT / "frontend" / "index.html")

@app.get("/")
def home():
    return {
        "application": "MedGemma Healthcare AI",
        "status": "running",
        "model": "medgemma:latest"
    }


@app.get("/health")
def health():
    try:
        available = check_model()

        if not available:
            raise HTTPException(
                status_code=503,
                detail="MedGemma model is not available."
            )

        return {
            "status": "healthy",
            "ollama": "connected",
            "model": "medgemma:latest"
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )



@app.post("/chat")
def chat(request: ChatRequest):
    try:
        # Retrieve relevant educational documents
        retrieved = retrieve_documents(
            request.question,
            top_k=3
        )

        # Build context for MedGemma
        context = build_context(retrieved)

        # Generate an answer
        result = generate_response(
            request.question,
            context
        )

        return {
            "status": "success",
            "question": request.question,
            "answer": result["response"],
            "model": result["model"],
            "sources": [
                {
                    "document": item["source"],
                    "similarity": round(item["score"], 4)
                }
                for item in retrieved
            ]
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
