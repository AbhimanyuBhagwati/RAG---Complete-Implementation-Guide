# src/retrieval/retriever.py
"""
FIXED Hybrid Retriever with Metadata Filtering
This solves the Boeing/JNJ bug by filtering BEFORE searching.

MAINTAINS BACKWARD COMPATIBILITY: Class is named HybridRetriever (not HybridRetrieverFixed)
"""
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from rank_bm25 import BM25Okapi
import re
import structlog

from src.config.settings import get_settings
from src.embeddings.local_embeddings import get_embedder
from src.vector_store.chroma_store import get_vector_store, SearchResult

logger = structlog.get_logger()


@dataclass
class RetrievalResult:
    """Result from hybrid retrieval."""
    id: str
    text: str
    score: float
    semantic_score: float
    bm25_score: float
    ticker: str
    year: str
    section: str
    metadata: Dict[str, Any]

    def to_context_string(self) -> str:
        """Format as context string for LLM."""
        return f"[Source: {self.ticker} {self.year} 10-K, {self.section}]\n{self.text}"


class HybridRetriever:
    """
    FIXED Hybrid retrieval with proper metadata filtering.
    
    Key Fix: Extract company/year from query BEFORE searching!
    """
    
    def __init__(
        self,
        semantic_weight: Optional[float] = None,
        bm25_weight: Optional[float] = None
    ):
        settings = get_settings()
        self.semantic_weight = semantic_weight or settings.SEMANTIC_WEIGHT
        self.bm25_weight = bm25_weight or settings.BM25_WEIGHT
        
        self.embedder = get_embedder()
        self.vector_store = get_vector_store()
        
        # Company ticker mapping
        self.COMPANY_NAMES = {
            # Full names to tickers
            'apple': 'AAPL',
            'microsoft': 'MSFT',
            'google': 'GOOGL',
            'alphabet': 'GOOGL',
            'amazon': 'AMZN',
            'meta': 'META',
            'facebook': 'META',
            'nvidia': 'NVDA',
            'tesla': 'TSLA',
            'walmart': 'WMT',
            'target': 'TGT',
            'costco': 'COST',
            'nike': 'NKE',
            'general motors': 'GM',
            'gm': 'GM',
            'ford': 'F',
            'boeing': 'BA',
            'jpmorgan': 'JPM',
            'jp morgan': 'JPM',
            'disney': 'DIS',
            'netflix': 'NFLX',
            'salesforce': 'CRM',
            'johnson & johnson': 'JNJ',
            'johnson and johnson': 'JNJ',
            'jnj': 'JNJ',
            "disney's": 'DIS',  # Add this
    'walt disney': 'DIS'
        }
        
        # BM25 index (built lazily)
        self._bm25_index = None
        self._bm25_docs = None

    def _extract_company_from_query(self, query: str) -> Optional[str]:
        """
        Extract company ticker from query.
        
        Examples:
        - "Boeing risk factors" -> "BA"
        - "What is AAPL revenue?" -> "AAPL"  
        - "Compare MSFT and GOOGL" -> None (multiple companies)
        """
        query_lower = query.lower()
        
        # First check for ticker symbols (all caps)
        ticker_pattern = r'\b([A-Z]{1,5})\b'
        ticker_matches = re.findall(ticker_pattern, query)
        
        # Filter to valid tickers (you could validate against your DB)
        valid_tickers = [t for t in ticker_matches if len(t) <= 5]
        
        if len(valid_tickers) == 1:
            logger.info("extracted_ticker", ticker=valid_tickers[0], query=query[:50])
            return valid_tickers[0]
        elif len(valid_tickers) > 1:
            # Multiple companies - don't filter
            logger.info("multiple_tickers_found", tickers=valid_tickers)
            return None
        
        # Check for company names
        found_companies = []
        for name, ticker in self.COMPANY_NAMES.items():
            if name in query_lower:
                found_companies.append(ticker)
        
        if len(found_companies) == 1:
            logger.info("extracted_company", 
                       company=found_companies[0], 
                       query=query[:50])
            return found_companies[0]
        elif len(found_companies) > 1:
            logger.info("multiple_companies_found", companies=found_companies)
            return None
        
        return None

    def _extract_year_from_query(self, query: str) -> Optional[str]:
        """
        Extract year from query.
        
        Examples:
        - "Apple 2023 revenue" -> "2023"
        - "What happened in fiscal 2022?" -> "2022"
        """
        # Look for 4-digit years (2020-2025)
        year_pattern = r'\b(202[0-5])\b'
        matches = re.findall(year_pattern, query)
        
        if len(matches) == 1:
            logger.info("extracted_year", year=matches[0], query=query[:50])
            return matches[0]
        
        return None

    def _tokenize(self, text: str) -> List[str]:
        """Simple tokenization for BM25."""
        return re.findall(r'\b\w+\b', text.lower())

    def _build_bm25_index(self, documents: List[SearchResult]) -> None:
        """Build BM25 index from documents."""
        self._bm25_docs = documents
        corpus = [self._tokenize(doc.text) for doc in documents]
        self._bm25_index = BM25Okapi(corpus)

    def retrieve(
        self,
        query: str,
        top_k: int = 10,
        filter_ticker: Optional[str] = None,
        filter_year: Optional[str] = None,
        use_hybrid: bool = True
    ) -> List[RetrievalResult]:
        """
        Retrieve relevant documents with SMART FILTERING.
        
        NEW BEHAVIOR:
        1. Extract company/year from query if not provided
        2. Filter BEFORE searching (prevents cross-company leakage)
        3. Then do semantic + BM25 search
        
        Args:
            query: Search query
            top_k: Number of results to return
            filter_ticker: Explicit ticker filter (overrides auto-detection)
            filter_year: Explicit year filter (overrides auto-detection)
            use_hybrid: Whether to use hybrid search
            
        Returns:
            List of retrieval results
        """
        # AUTO-DETECT company and year if not provided
        auto_ticker = self._extract_company_from_query(query) if not filter_ticker else None
        auto_year = self._extract_year_from_query(query) if not filter_year else None
        
        # Use explicit filters first, then auto-detected
        final_ticker = filter_ticker or auto_ticker
        final_year = filter_year or auto_year
        
        logger.info("retrieving", 
                   query=query[:50], 
                   top_k=top_k,
                   filter_ticker=final_ticker,
                   filter_year=final_year)
        
        # Build filter metadata
        filter_metadata = {}
        if final_ticker:
            filter_metadata["ticker"] = final_ticker
        if final_year:
            filter_metadata["year"] = final_year
        
        # Semantic search with filtering
        query_embedding = self.embedder.embed_query(query)
        semantic_results = self.vector_store.search(
            query_embedding=query_embedding,
            top_k=top_k * 3 if use_hybrid else top_k,
            filter_metadata=filter_metadata if filter_metadata else None
        )
        
        if not semantic_results:
            logger.warning("no_results_found", 
                         query=query[:50],
                         filters=filter_metadata)
            return []
        
        if not use_hybrid:
            return [
                self._to_retrieval_result(r, r.score, 0.0)
                for r in semantic_results[:top_k]
            ]
        
        # Hybrid: combine with BM25
        self._build_bm25_index(semantic_results)
        
        query_tokens = self._tokenize(query)
        bm25_scores = self._bm25_index.get_scores(query_tokens)
        
        # Normalize BM25 scores
        max_bm25 = max(bm25_scores) if max(bm25_scores) > 0 else 1
        normalized_bm25 = [s / max_bm25 for s in bm25_scores]
        
        # Combine scores
        combined_results = []
        for i, doc in enumerate(semantic_results):
            combined_score = (
                self.semantic_weight * doc.score +
                self.bm25_weight * normalized_bm25[i]
            )
            
            combined_results.append(
                self._to_retrieval_result(
                    doc,
                    semantic_score=doc.score,
                    bm25_score=normalized_bm25[i],
                    combined_score=combined_score
                )
            )
        
        # Sort by combined score
        combined_results.sort(key=lambda x: x.score, reverse=True)
        
        logger.info("retrieval_complete", 
                   results=len(combined_results[:top_k]),
                   filtered_by=filter_metadata)
        
        return combined_results[:top_k]

    def _to_retrieval_result(
        self,
        search_result: SearchResult,
        semantic_score: float,
        bm25_score: float,
        combined_score: Optional[float] = None
    ) -> RetrievalResult:
        """Convert SearchResult to RetrievalResult."""
        metadata = search_result.metadata
        
        return RetrievalResult(
            id=search_result.id,
            text=search_result.text,
            score=combined_score or semantic_score,
            semantic_score=semantic_score,
            bm25_score=bm25_score,
            ticker=metadata.get("ticker", "Unknown"),
            year=metadata.get("year", "Unknown"),
            section=metadata.get("section_title", "Unknown"),
            metadata=metadata
        )


# Singleton
_retriever: Optional[HybridRetriever] = None

def get_retriever() -> HybridRetriever:
    """Get or create retriever instance."""
    global _retriever
    if _retriever is None:
        _retriever = HybridRetriever()
    return _retriever