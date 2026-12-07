import chromadb
from chromadb.config import Settings as ChromaSettings
from typing import List, Optional, Dict, Any
from dataclasses import dataclass
import structlog

from src.config.settings import get_settings

logger = structlog.get_logger()


@dataclass
class SearchResult:
    """Search result from vector store."""
    id: str
    text: str
    score: float
    metadata: Dict[str, Any]


class ChromaVectorStore:
    """
    ChromaDB vector store for SEC filings.
    
    Features:
    - Persistent storage
    - Metadata filtering
    - Fast similarity search
    """
    
    def __init__(
        self,
        collection_name: str = "sec_filings",
        persist_directory: Optional[str] = None
    ):
        settings = get_settings()
        
        self.persist_directory = persist_directory or str(settings.CHROMA_DIR)
        self.collection_name = collection_name
        
        # Initialize client with persistence
        self.client = chromadb.PersistentClient(
            path=self.persist_directory,
            settings=ChromaSettings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}  # Cosine similarity
        )
        
        logger.info(
            "chroma_initialized",
            collection=self.collection_name,
            persist_dir=self.persist_directory,
            document_count=self.collection.count()
        )
    
    def add_documents(
        self,
        ids: List[str],
        texts: List[str],
        embeddings: List[List[float]],
        metadatas: Optional[List[Dict[str, Any]]] = None
    ) -> None:
        """
        Add documents to the vector store.
        
        Args:
            ids: Document IDs
            texts: Document texts
            embeddings: Document embeddings
            metadatas: Document metadata
        """
        if metadatas is None:
            metadatas = [{}] * len(ids)
        
        # Clean metadata (ChromaDB requires str, int, float, bool)
        cleaned_metadatas = []
        for metadata in metadatas:
            cleaned = {}
            for key, value in metadata.items():
                if value is None:
                    cleaned[key] = ""
                elif isinstance(value, (str, int, float, bool)):
                    cleaned[key] = value
                else:
                    cleaned[key] = str(value)
            cleaned_metadatas.append(cleaned)
        
        # Add in batches
        batch_size = 500
        for i in range(0, len(ids), batch_size):
            batch_ids = ids[i:i + batch_size]
            batch_texts = texts[i:i + batch_size]
            batch_embeddings = embeddings[i:i + batch_size]
            batch_metadatas = cleaned_metadatas[i:i + batch_size]
            
            self.collection.add(
                ids=batch_ids,
                documents=batch_texts,
                embeddings=batch_embeddings,
                metadatas=batch_metadatas
            )
        
        logger.info("documents_added", count=len(ids))
    
    def search(
        self,
        query_embedding: List[float],
        top_k: int = 10,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[SearchResult]:
        """
        Search for similar documents.
        
        Args:
            query_embedding: Query vector
            top_k: Number of results
            filter_metadata: Optional metadata filter
            
        Returns:
            List of SearchResult objects
        """
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=filter_metadata,
            include=["documents", "metadatas", "distances"]
        )
        
        search_results = []
        
        if results["ids"] and results["ids"][0]:
            for i, doc_id in enumerate(results["ids"][0]):
                # Convert distance to similarity score
                distance = results["distances"][0][i] if results["distances"] else 0
                score = 1 - distance  # Cosine distance to similarity
                
                search_results.append(SearchResult(
                    id=doc_id,
                    text=results["documents"][0][i] if results["documents"] else "",
                    score=score,
                    metadata=results["metadatas"][0][i] if results["metadatas"] else {}
                ))
        
        return search_results
    
    def count(self) -> int:
        """Get number of documents in collection."""
        return self.collection.count()
    
    def delete_all(self) -> None:
        """Delete all documents in collection."""
        # Get all IDs
        all_ids = self.collection.get()["ids"]
        if all_ids:
            self.collection.delete(ids=all_ids)
        logger.info("collection_cleared")
    
    def get_by_ticker(self, ticker: str, top_k: int = 100) -> List[SearchResult]:
        """Get all documents for a specific ticker."""
        results = self.collection.get(
            where={"ticker": ticker},
            limit=top_k,
            include=["documents", "metadatas"]
        )
        
        return [
            SearchResult(
                id=results["ids"][i],
                text=results["documents"][i] if results["documents"] else "",
                score=1.0,
                metadata=results["metadatas"][i] if results["metadatas"] else {}
            )
            for i in range(len(results["ids"]))
        ]


# Singleton instance
_vector_store: Optional[ChromaVectorStore] = None


def get_vector_store() -> ChromaVectorStore:
    """Get or create vector store instance."""
    global _vector_store
    if _vector_store is None:
        _vector_store = ChromaVectorStore()
    return _vector_store
