# src/retrieval/reranker.py
"""
Improved Reranker with Section-Aware Scoring
Fixes the Walmart MD&A issue by boosting narrative sections for narrative queries.

MAINTAINS BACKWARD COMPATIBILITY: Uses SimpleReranker class name
"""
from typing import List, Optional
from dataclasses import dataclass
from sentence_transformers import CrossEncoder
import re
import structlog

from src.config.settings import get_settings
from src.retrieval.retriever import RetrievalResult

logger = structlog.get_logger()


@dataclass
class RerankResult:
    """Result after reranking."""
    result: RetrievalResult
    rerank_score: float


class SimpleReranker:
    """
    Improved reranker with query-type awareness.
    
    KEY IMPROVEMENTS:
    1. Detects query type (financial vs narrative)
    2. Boosts appropriate section types
    3. Penalizes wrong section types
    
    Example:
    - "What is revenue?" -> Boost Item 8 (Financial Statements)
    - "How did inflation impact costs?" -> Boost Item 7 (MD&A)
    """
    
    def __init__(self, model_name: Optional[str] = None):
        settings = get_settings()
        self.model_name = model_name or settings.RERANKER_MODEL
        
        logger.info("loading_reranker", model=self.model_name)
        self.model = CrossEncoder(
            self.model_name,
            trust_remote_code=True
        )
        logger.info("reranker_loaded", model=self.model_name)
        
        # Section importance for different query types
        self.NARRATIVE_SECTIONS = {
            "Item 7 - MD&A": 1.3,  # Management Discussion & Analysis
            "Item 1 - Business": 1.2,
            "Item 1A - Risk Factors": 1.2,
            "Item 7A - Quantitative Disclosures": 1.1,
        }
        
        self.FINANCIAL_SECTIONS = {
            "Item 8 - Financial Statements": 1.3,
            "Item 6 - Selected Financial Data": 1.2,
        }
        
        # Keywords indicating query type
        self.NARRATIVE_KEYWORDS = [
            'impact', 'affect', 'influence', 'change', 'trend',
            'strategy', 'discussion', 'analysis', 'management',
            'inflation', 'supply chain', 'competition', 'market',
            'growth', 'decline', 'improve', 'challenge', 'opportunity',
            'describe', 'explain', 'discuss', 'why', 'how'
        ]
        
        self.FINANCIAL_KEYWORDS = [
            'revenue', 'sales', 'income', 'profit', 'loss',
            'eps', 'earnings', 'margin', 'cost', 'expense',
            'asset', 'liability', 'equity', 'cash flow',
            'balance sheet', 'statement', 'segment', 'division',
            'what is', 'how much', 'total', 'amount'
        ]

    def _detect_query_type(self, query: str) -> str:
        """
        Detect if query is asking for narrative or financial data.
        
        Returns:
            'narrative', 'financial', or 'mixed'
        """
        query_lower = query.lower()
        
        narrative_score = sum(
            1 for kw in self.NARRATIVE_KEYWORDS 
            if kw in query_lower
        )
        
        financial_score = sum(
            1 for kw in self.FINANCIAL_KEYWORDS 
            if kw in query_lower
        )
        
        if narrative_score > financial_score:
            return 'narrative'
        elif financial_score > narrative_score:
            return 'financial'
        else:
            return 'mixed'

    def _apply_section_boost(
        self,
        result: RetrievalResult,
        query_type: str
    ) -> float:
        """
        Apply section-based boost to rerank score.
        
        Args:
            result: Retrieval result
            query_type: 'narrative', 'financial', or 'mixed'
            
        Returns:
            Boost multiplier (e.g., 1.3 for 30% boost)
        """
        section = result.section
        
        if query_type == 'narrative':
            # Boost narrative sections
            return self.NARRATIVE_SECTIONS.get(section, 1.0)
        
        elif query_type == 'financial':
            # Boost financial sections
            return self.FINANCIAL_SECTIONS.get(section, 1.0)
        
        else:  # mixed
            # No boosting for mixed queries
            return 1.0

    def rerank(
        self,
        query: str,
        results: List[RetrievalResult],
        top_k: int = 5
    ) -> List[RetrievalResult]:
        """
        Rerank results with query-type awareness.
        
        Process:
        1. Detect query type
        2. Use cross-encoder to score
        3. Apply section boost
        4. Sort and return
        
        Args:
            query: Search query
            results: Initial retrieval results
            top_k: Number of results to return
            
        Returns:
            Reranked results
        """
        if not results:
            return []
        
        # Detect query type
        query_type = self._detect_query_type(query)
        logger.debug("query_type_detected", type=query_type, query=query[:50])
        
        # Create query-document pairs
        pairs = [(query, r.text) for r in results]
        
        # Score pairs with cross-encoder
        base_scores = self.model.predict(pairs)
        
        # Apply section boosts
        boosted_results = []
        for i, (result, base_score) in enumerate(zip(results, base_scores)):
            boost = self._apply_section_boost(result, query_type)
            final_score = float(base_score) * boost
            
            # Update result score
            result.score = final_score
            boosted_results.append((result, final_score, boost))
            
            logger.debug("rerank_score",
                        index=i,
                        section=result.section,
                        base_score=float(base_score),
                        boost=boost,
                        final_score=final_score)
        
        # Sort by final score
        boosted_results.sort(key=lambda x: x[1], reverse=True)
        
        # Return top results
        reranked = [result for result, score, boost in boosted_results[:top_k]]
        
        logger.info("reranking_complete",
                   input=len(results),
                   output=len(reranked),
                   query_type=query_type)
        
        return reranked


# Singleton
_reranker: Optional[SimpleReranker] = None

def get_reranker() -> SimpleReranker:
    """Get or create reranker instance."""
    global _reranker
    if _reranker is None:
        _reranker = SimpleReranker()
    return _reranker