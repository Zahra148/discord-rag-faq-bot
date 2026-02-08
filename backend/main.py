# backend/main.py

from pydantic import BaseModel
from fastapi import FastAPI
from backend.utils.logger import logger
from backend.rag_service import query_vector_store
from fastapi import HTTPException
from fastapi.middleware.cors import CORSMiddleware
import traceback

app = FastAPI(title="Discord RAG FAQ Bot")

# -----------------------------
# CORS Middleware
# -----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # OK for local dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# Request Model
# -----------------------------
class RAGQuery(BaseModel):
    query: str

# -----------------------------
# Routes
# -----------------------------
@app.get("/health")
def health_check():
    logger.info("Health check called")
    return {"status": "ok"}


@app.post("/api/rag-query")
def rag_query(payload: RAGQuery):
    try:
        query = payload.query

        if not query or not query.strip():   # ⬅️ ADD THIS
            raise HTTPException(
                status_code=400,
                detail="Query cannot be empty"
            )

        logger.info(f"RAG query received: {query}")
        return query_vector_store(query)

    except HTTPException:
        raise

    except Exception:
        logger.error(f"Error in RAG query:\n{traceback.format_exc()}")
        return {"answer": "❌ Error processing query", "sources": []}
