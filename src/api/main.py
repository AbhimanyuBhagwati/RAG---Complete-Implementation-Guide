# src/api/main.py
"""
Complete FastAPI application for FilingNectar RAG System.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import structlog

from src.config.settings import get_settings

# Import routes
from src.api.routes import query, health
from src.api.routes.metadata import router as metadata_router

logger = structlog.get_logger()
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager - runs on startup and shutdown."""
    # Startup
    logger.info("api_starting", version=settings.APP_VERSION)
    yield
    # Shutdown
    logger.info("api_shutdown")


# Create FastAPI app
app = FastAPI(
    title="FilingNectar API",
    description="AI-Powered SEC Filing Analysis using RAG",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS - Allow all origins for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change this in production!
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, tags=["Health"])
app.include_router(query.router, tags=["Query"])
app.include_router(metadata_router)


@app.get("/")
async def root():
    """Root endpoint - API information."""
    return {
        "name": "FilingNectar API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "description": "SEC 10-K Filing Analysis using RAG"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.api.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=True  # Auto-reload on code changes
    )