# src/retrieval/query_engine.py
"""
Query engine orchestrating the full retrieval pipeline.
"""
from typing import List, Optional
import structlog

from src.config.settings import get_settings
from src.retrieval.retriever import HybridRetriever, RetrievalResult, get_retriever
from src.retrieval.reranker import SimpleReranker, get_reranker

logger = structlog.get_logger()


class QueryEngine:
    """
    Orchestrates the full retrieval pipeline:
    1. Hybrid retrieval (semantic + BM25)
    2. Reranking
    3. Context formatting
    """
    
    def __init__(
        self,
        use_hybrid: Optional[bool] = None,
        use_reranking: Optional[bool] = None
    ):
        settings = get_settings()
        self.use_hybrid = use_hybrid if use_hybrid is not None else settings.USE_HYBRID_SEARCH
        self.use_reranking = use_reranking if use_reranking is not None else settings.USE_RERANKING
        
        self.top_k_retrieval = settings.TOP_K_RETRIEVAL
        self.top_k_final = settings.TOP_K_RERANK
        
        self.retriever = get_retriever()
        self.reranker = get_reranker() if self.use_reranking else None
        
        logger.info(
            "query_engine_initialized",
            use_hybrid=self.use_hybrid,
            use_reranking=self.use_reranking
        )
    
    def retrieve(
        self,
        query: str,
        top_k: Optional[int] = None,
        filter_ticker: Optional[str] = None,
        filter_year: Optional[str] = None
    ) -> List[RetrievalResult]:
        """
        Retrieve relevant documents for a query.
        
        Args:
            query: Search query
            top_k: Number of results
            filter_ticker: Filter by company
            filter_year: Filter by year
            
        Returns:
            List of retrieval results
        """
        final_top_k = top_k or self.top_k_final
        
        # Initial retrieval
        results = self.retriever.retrieve(
            query=query,
            top_k=self.top_k_retrieval,
            filter_ticker=filter_ticker,
            filter_year=filter_year,
            use_hybrid=self.use_hybrid
        )
        
        if not results:
            return []
        
        # Rerank if enabled
        if self.use_reranking and self.reranker:
            results = self.reranker.rerank(
                query=query,
                results=results,
                top_k=final_top_k
            )
        else:
            results = results[:final_top_k]
        
        return results
    
    def get_context(
        self,
        query: str,
        max_tokens: int = 4000,
        filter_ticker: Optional[str] = None,
        filter_year: Optional[str] = None
    ) -> str:
        """
        Get formatted context string for LLM.
        
        Args:
            query: Search query
            max_tokens: Maximum context tokens
            filter_ticker: Filter by company
            filter_year: Filter by year
            
        Returns:
            Formatted context string
        """
        results = self.retrieve(
            query=query,
            filter_ticker=filter_ticker,
            filter_year=filter_year
        )
        
        if not results:
            return "No relevant documents found."
        
        # Build context with token limit
        context_parts = []
        current_length = 0
        
        for result in results:
            context_str = result.to_context_string()
            # Rough token estimate (4 chars per token)
            estimated_tokens = len(context_str) // 4
            
            if current_length + estimated_tokens > max_tokens:
                break
            
            context_parts.append(context_str)
            current_length += estimated_tokens
        
        return "\n\n---\n\n".join(context_parts)


# Singleton
_query_engine: Optional[QueryEngine] = None

def get_query_engine() -> QueryEngine:
    """Get or create query engine instance."""
    global _query_engine
    if _query_engine is None:
        _query_engine = QueryEngine()
    return _query_engine