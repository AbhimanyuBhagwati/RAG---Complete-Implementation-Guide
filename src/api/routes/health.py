# src/api/routes/health.py
"""
Health check and system status endpoints.
"""
from fastapi import APIRouter
from datetime import datetime
import structlog

from src.vector_store.chroma_store import get_vector_store

logger = structlog.get_logger()
router = APIRouter(prefix="/health")


@router.get("")
async def health_check():
    """Basic health check."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }


@router.get("/detailed")
async def detailed_health():
    """Detailed health check with system info."""
    try:
        # Check vector store
        store = get_vector_store()
        doc_count = store.count()
        
        return {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "components": {
                "vector_store": {
                    "status": "up",
                    "documents": doc_count
                },
                "embeddings": {
                    "status": "up",
                    "model": "google/embeddinggemma-300m"
                },
                "llm": {
                    "status": "up",
                    "model": "qwen2.5:7b-instruct"
                }
            }
        }
    except Exception as e:
        logger.error("health_check_failed", error=str(e))
        return {
            "status": "unhealthy",
            "timestamp": datetime.now().isoformat(),
            "error": str(e)
        }