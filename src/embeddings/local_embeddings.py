from typing import List, Optional
import torch
from sentence_transformers import SentenceTransformer
import structlog
from tqdm import tqdm

from src.config.settings import get_settings

logger = structlog.get_logger()


class LocalEmbeddings:
    """
    Generate embeddings locally using EmbeddingGemma-300M.
    
    Features:
    - Runs on Apple Silicon (MPS)
    - 768-dimensional embeddings
    - Batch processing for efficiency
    - Memory efficient
    """
    
    def __init__(
        self,
        model_name: Optional[str] = None,
        device: Optional[str] = None,
    ):
        settings = get_settings()
        
        self.model_name = model_name or settings.EMBEDDING_MODEL
        
        # Set device
        if device:
            self.device = device
        elif torch.backends.mps.is_available():
            self.device = "mps"
        elif torch.cuda.is_available():
            self.device = "cuda"
        else:
            self.device = "cpu"
        
        logger.info("loading_embedding_model", model=self.model_name, device=self.device)
        
        # Load model
        self.model = SentenceTransformer(
            self.model_name,
            device=self.device,
            trust_remote_code=True  # Required for some models
        )
        
        self.dimension = self.model.get_sentence_embedding_dimension()
        
        logger.info(
            "embedding_model_loaded",
            model=self.model_name,
            dimension=self.dimension,
            device=self.device
        )
    
    def embed_text(self, text: str) -> List[float]:
        """
        Generate embedding for a single text.
        
        Args:
            text: Text to embed
            
        Returns:
            List of floats (embedding vector)
        """
        if not text or not text.strip():
            return [0.0] * self.dimension
        
        embedding = self.model.encode(
            text,
            normalize_embeddings=True,  # L2 normalize
            show_progress_bar=False
        )
        
        return embedding.tolist()
    
    def embed_query(self, query: str) -> List[float]:
        """
        Generate embedding for a search query.
        Same as embed_text but semantically named for clarity.
        """
        return self.embed_text(query)
    
    def embed_batch(
        self,
        texts: List[str],
        batch_size: int = 32,
        show_progress: bool = True
    ) -> List[List[float]]:
        """
        Generate embeddings for multiple texts.
        
        Args:
            texts: List of texts to embed
            batch_size: Number of texts per batch
            show_progress: Whether to show progress bar
            
        Returns:
            List of embeddings
        """
        if not texts:
            return []
        
        # Filter empty texts but track positions
        valid_texts = []
        valid_indices = []
        
        for i, text in enumerate(texts):
            if text and text.strip():
                valid_texts.append(text)
                valid_indices.append(i)
        
        if not valid_texts:
            return [[0.0] * self.dimension] * len(texts)
        
        # Embed in batches
        embeddings = self.model.encode(
            valid_texts,
            batch_size=batch_size,
            normalize_embeddings=True,
            show_progress_bar=show_progress,
            convert_to_numpy=True
        )
        
        # Map back to original positions
        result = [[0.0] * self.dimension] * len(texts)
        for idx, emb in zip(valid_indices, embeddings):
            result[idx] = emb.tolist()
        
        return result
    
    def get_dimension(self) -> int:
        """Get embedding dimension."""
        return self.dimension


# Singleton instance for efficiency
_embedder: Optional[LocalEmbeddings] = None


def get_embedder() -> LocalEmbeddings:
    """Get or create embedder instance."""
    global _embedder
    if _embedder is None:
        _embedder = LocalEmbeddings()
    return _embedder


def embed_text(text: str) -> List[float]:
    """Convenience function to embed text."""
    return get_embedder().embed_text(text)


def embed_query(query: str) -> List[float]:
    """Convenience function to embed query."""
    return get_embedder().embed_query(query)


def embed_batch(texts: List[str]) -> List[List[float]]:
    """Convenience function to embed multiple texts."""
    return get_embedder().embed_batch(texts)
