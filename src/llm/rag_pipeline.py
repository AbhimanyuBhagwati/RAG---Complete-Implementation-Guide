# src/llm/rag_pipeline.py
"""
Complete RAG pipeline with CACHING.
"""
from typing import Optional, Generator, List
from dataclasses import dataclass
import time
import structlog

from src.retrieval.query_engine import QueryEngine, get_query_engine
from src.retrieval.retriever import RetrievalResult
from src.llm.ollama_client import OllamaClient, get_llm_client, GenerationResult
from src.llm.prompts import (
    SYSTEM_PROMPT,
    RAG_PROMPT_TEMPLATE,
    COMPARISON_PROMPT_TEMPLATE,
    FINANCIAL_ANALYSIS_PROMPT
)
from src.retrieval.cache import get_cache

logger = structlog.get_logger()

@dataclass
class RAGResponse:
    """Complete RAG response with sources."""
    answer: str
    sources: List[RetrievalResult]
    model: str
    prompt_tokens: int
    completion_tokens: int
    retrieval_time_ms: float
    generation_time_ms: float
    total_time_ms: float
    cached: bool = False

class RAGPipeline:
    """Complete RAG pipeline with caching."""
    
    def __init__(self, use_cache: bool = True):
        self.query_engine = get_query_engine()
        self.llm = get_llm_client()
        self.cache = get_cache() if use_cache else None
        self.use_cache = use_cache
        logger.info("rag_pipeline_initialized", caching_enabled=use_cache)
    
    def query(
        self,
        question: str,
        filter_ticker: Optional[str] = None,
        filter_year: Optional[str] = None,
        max_context_tokens: int = 4000
    ) -> RAGResponse:
        """Execute full RAG pipeline with caching."""
        start_time = time.time()
        
        # Check cache first!
        if self.use_cache and self.cache:
            cache_key = f"{question}:{filter_ticker}:{filter_year}"
            cached_response = self.cache.get(cache_key)
            if cached_response:
                logger.info("cache_hit", question=question[:50])
                cached_response.cached = True
                return cached_response
        
        prompt_template = self._select_prompt(question)
        
        # Retrieve
        retrieval_start = time.time()
        results = self.query_engine.retrieve(
            query=question,
            filter_ticker=filter_ticker,
            filter_year=filter_year
        )
        retrieval_time = (time.time() - retrieval_start) * 1000
        
        if not results:
            response = RAGResponse(
                answer="I couldn't find any relevant information in the SEC filings for your question.",
                sources=[],
                model=self.llm.model,
                prompt_tokens=0,
                completion_tokens=0,
                retrieval_time_ms=retrieval_time,
                generation_time_ms=0,
                total_time_ms=(time.time() - start_time) * 1000,
                cached=False
            )
            return response
        
        # Format context
        context = "\n\n---\n\n".join([r.to_context_string() for r in results])
        
        # Build prompt
        prompt = prompt_template.format(context=context, question=question)
        
        # Generate
        generation_start = time.time()
        gen_result = self.llm.generate(prompt=prompt, system_prompt=SYSTEM_PROMPT)
        generation_time = (time.time() - generation_start) * 1000
        total_time = (time.time() - start_time) * 1000
        
        logger.info(
            "rag_query_complete",
            question=question[:50],
            sources=len(results),
            retrieval_ms=retrieval_time,
            generation_ms=generation_time,
            total_ms=total_time
        )
        
        response = RAGResponse(
            answer=gen_result.answer,
            sources=results,
            model=gen_result.model,
            prompt_tokens=gen_result.prompt_tokens,
            completion_tokens=gen_result.completion_tokens,
            retrieval_time_ms=retrieval_time,
            generation_time_ms=generation_time,
            total_time_ms=total_time,
            cached=False
        )
        
        # Store in cache
        if self.use_cache and self.cache:
            cache_key = f"{question}:{filter_ticker}:{filter_year}"
            self.cache.set(cache_key, response)
        
        return response
    
    def query_stream(self, question: str, filter_ticker: Optional[str] = None,
                    filter_year: Optional[str] = None, max_context_tokens: int = 4000) -> Generator[str, None, None]:
        """Execute RAG pipeline with streaming response."""
        prompt_template = self._select_prompt(question)
        results = self.query_engine.retrieve(query=question, filter_ticker=filter_ticker, filter_year=filter_year)
        if not results:
            yield "I couldn't find any relevant information in the SEC filings for your question."
            return
        context = "\n\n---\n\n".join([r.to_context_string() for r in results])
        prompt = prompt_template.format(context=context, question=question)
        yield from self.llm.generate_stream(prompt=prompt, system_prompt=SYSTEM_PROMPT)
    
    def _select_prompt(self, question: str) -> str:
        """Select appropriate prompt based on question type."""
        question_lower = question.lower()
        comparison_keywords = ["compare", "versus", "vs", "difference", "between"]
        if any(kw in question_lower for kw in comparison_keywords):
            return COMPARISON_PROMPT_TEMPLATE
        analysis_keywords = ["analyze", "analysis", "performance", "trend", "growth"]
        if any(kw in question_lower for kw in analysis_keywords):
            return FINANCIAL_ANALYSIS_PROMPT
        return RAG_PROMPT_TEMPLATE

_rag_pipeline: Optional[RAGPipeline] = None

def get_rag_pipeline() -> RAGPipeline:
    """Get or create RAG pipeline instance with caching."""
    global _rag_pipeline
    if _rag_pipeline is None:
        _rag_pipeline = RAGPipeline(use_cache=True)
    return _rag_pipeline
