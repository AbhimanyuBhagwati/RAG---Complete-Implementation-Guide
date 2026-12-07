from pydantic_settings import BaseSettings
from typing import Optional
from pathlib import Path


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # Project Info
    APP_NAME: str = "FilingNectar"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # Paths
    BASE_DIR: Path = Path(__file__).parent.parent.parent
    DATA_DIR: Path = BASE_DIR / "data"
    SEC_FILINGS_DIR: Path = DATA_DIR / "sec_filings"
    PROCESSED_DIR: Path = DATA_DIR / "processed"
    CHUNKS_DIR: Path = DATA_DIR / "chunks"
    CHROMA_DIR: Path = DATA_DIR / "chroma_db"
    
    # Embedding Model (Local)
    EMBEDDING_MODEL: str = "google/embeddinggemma-300m"
    EMBEDDING_DIMENSION: int = 768
    EMBEDDING_DEVICE: str = "mps"  # Metal Performance Shaders for M3
    
    # Reranker Model (Local)
    RERANKER_MODEL: str = "ibm-granite/granite-embedding-reranker-english-r2"
    USE_RERANKING: bool = True
    
    # LLM (Ollama)
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    LLM_MODEL: str = "qwen2.5:7b-instruct"
    LLM_TEMPERATURE: float = 0.3
    LLM_MAX_TOKENS: int = 2048
    
    # Chunking
    CHUNK_SIZE: int = 1000  # tokens
    CHUNK_OVERLAP: int = 200
    
    # Retrieval
    TOP_K_RETRIEVAL: int = 20  # Initial retrieval
    TOP_K_RERANK: int = 5     # After reranking
    USE_HYBRID_SEARCH: bool = True
    SEMANTIC_WEIGHT: float = 0.7
    BM25_WEIGHT: float = 0.3
    
    # API
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    
    class Config:
        env_file = ".env"
        extra = "ignore"


# Global settings instance
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get cached settings instance."""
    global _settings
    if _settings is None:
        _settings = Settings()
        
        # Create directories if they don't exist
        for dir_path in [
            _settings.DATA_DIR,
            _settings.SEC_FILINGS_DIR,
            _settings.PROCESSED_DIR,
            _settings.CHUNKS_DIR,
            _settings.CHROMA_DIR
        ]:
            dir_path.mkdir(parents=True, exist_ok=True)
    
    return _settings