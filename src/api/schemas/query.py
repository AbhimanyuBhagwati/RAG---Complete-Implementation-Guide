# src/api/schemas/query.py
"""
Pydantic schemas for query API.
Request and response models with validation.
"""
from pydantic import BaseModel, Field
from typing import List, Optional


class QueryRequest(BaseModel):
    """Request model for RAG query."""
    question: str = Field(
        ..., 
        description="Question to answer",
        min_length=3,
        example="What is Apple's total revenue for 2023?"
    )
    filter_ticker: Optional[str] = Field(
        None,
        description="Filter by company ticker (e.g., AAPL, MSFT)",
        example="AAPL"
    )
    filter_year: Optional[str] = Field(
        None,
        description="Filter by year (e.g., 2023, 2024)",
        example="2023"
    )
    top_k: int = Field(
        5,
        ge=1,
        le=20,
        description="Number of sources to retrieve"
    )


class SourceItem(BaseModel):
    """A source document with metadata."""
    id: str = Field(..., description="Unique chunk ID")
    ticker: str = Field(..., description="Company ticker symbol")
    year: str = Field(..., description="Filing year")
    section: str = Field(..., description="Section title")
    text: str = Field(..., description="Document text excerpt")
    score: float = Field(..., description="Relevance score")


class QueryResponse(BaseModel):
    """Response from RAG query."""
    answer: str = Field(..., description="AI-generated answer")
    sources: List[SourceItem] = Field(..., description="Source documents used")
    model: str = Field(..., description="LLM model used")
    retrieval_time_ms: float = Field(..., description="Retrieval time in milliseconds")
    generation_time_ms: float = Field(..., description="Generation time in milliseconds")
    total_time_ms: float = Field(..., description="Total query time in milliseconds")


class SearchRequest(BaseModel):
    """Request model for document search."""
    query: str = Field(
        ...,
        description="Search query",
        min_length=2,
        example="Apple revenue"
    )
    filter_ticker: Optional[str] = Field(
        None,
        description="Filter by company ticker",
        example="AAPL"
    )
    filter_year: Optional[str] = Field(
        None,
        description="Filter by year",
        example="2023"
    )
    top_k: int = Field(
        10,
        ge=1,
        le=50,
        description="Number of results to return"
    )


class SearchResponse(BaseModel):
    """Response from document search."""
    results: List[SourceItem] = Field(..., description="Search results")
    total: int = Field(..., description="Total number of results")
    query: str = Field(..., description="Original search query")
    time_ms: float = Field(..., description="Search time in milliseconds")