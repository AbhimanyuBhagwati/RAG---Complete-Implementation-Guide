# src/api/routes/query.py
"""
Query and search API endpoints.
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
import json
import time
import structlog

from src.llm.rag_pipeline import get_rag_pipeline
from src.retrieval.query_engine import get_query_engine
from src.api.schemas.query import (
    QueryRequest, QueryResponse, SourceItem,
    SearchRequest, SearchResponse
)

logger = structlog.get_logger()
router = APIRouter(prefix="/query")


@router.post("", response_model=QueryResponse)
async def query_rag(request: QueryRequest):
    """
    Main RAG query endpoint.
    
    Returns an AI-generated answer based on SEC filing excerpts.
    """
    try:
        logger.info("query_received", question=request.question[:50])
        
        rag = get_rag_pipeline()
        
        response = rag.query(
            question=request.question,
            filter_ticker=request.filter_ticker,
            filter_year=request.filter_year
        )
        
        # Format response
        return QueryResponse(
            answer=response.answer,
            sources=[
                SourceItem(
                    id=s.id,
                    ticker=s.ticker,
                    year=s.year,
                    section=s.section,
                    text=s.text[:500] + "..." if len(s.text) > 500 else s.text,
                    score=s.score
                )
                for s in response.sources
            ],
            model=response.model,
            retrieval_time_ms=response.retrieval_time_ms,
            generation_time_ms=response.generation_time_ms,
            total_time_ms=response.total_time_ms
        )
        
    except Exception as e:
        logger.error("query_failed", error=str(e), question=request.question[:50])
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/stream")
async def query_rag_stream(request: QueryRequest):
    """
    Streaming RAG query endpoint.
    
    Returns Server-Sent Events with text chunks as they're generated.
    """
    try:
        logger.info("stream_query_received", question=request.question[:50])
        
        rag = get_rag_pipeline()
        
        async def generate():
            """Generate SSE events."""
            try:
                for chunk in rag.query_stream(
                    question=request.question,
                    filter_ticker=request.filter_ticker,
                    filter_year=request.filter_year
                ):
                    yield f"data: {json.dumps({'chunk': chunk})}\n\n"
                
                yield "data: [DONE]\n\n"
                
            except Exception as e:
                logger.error("stream_failed", error=str(e))
                yield f"data: {json.dumps({'error': str(e)})}\n\n"
        
        return StreamingResponse(
            generate(),
            media_type="text/event-stream"
        )
        
    except Exception as e:
        logger.error("stream_query_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/search", response_model=SearchResponse)
async def search_documents(request: SearchRequest):
    """
    Search SEC filings without LLM generation.
    
    Returns relevant document excerpts with scores.
    """
    try:
        logger.info("search_received", query=request.query[:50])
        
        start_time = time.time()
        
        engine = get_query_engine()
        results = engine.retrieve(
            query=request.query,
            top_k=request.top_k,
            filter_ticker=request.filter_ticker,
            filter_year=request.filter_year
        )
        
        elapsed = (time.time() - start_time) * 1000
        
        return SearchResponse(
            results=[
                SourceItem(
                    id=r.id,
                    ticker=r.ticker,
                    year=r.year,
                    section=r.section,
                    text=r.text,
                    score=r.score
                )
                for r in results
            ],
            total=len(results),
            query=request.query,
            time_ms=elapsed
        )
        
    except Exception as e:
        logger.error("search_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))