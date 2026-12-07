# src/processing/chunker.py
"""
Smart chunking for SEC filings with metadata preservation.
"""
from dataclasses import dataclass
from typing import List, Optional, Dict
from pathlib import Path
import hashlib
import json
import tiktoken
import structlog

from src.config.settings import get_settings
from src.processing.html_extractor import ExtractedFiling, ExtractedSection
from src.processing.text_splitter import RecursiveTextSplitter

logger = structlog.get_logger()


@dataclass
class Chunk:
    """A text chunk with metadata."""
    id: str
    text: str
    metadata: Dict
    token_count: int
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "text": self.text,
            "metadata": self.metadata,
            "token_count": self.token_count,
        }


class SECChunker:
    """
    Smart chunking for SEC filings.
    
    Features:
    - Section-aware chunking
    - Metadata preservation (ticker, year, section)
    - Token counting
    - Overlap for context preservation
    """
    
    def __init__(
        self,
        chunk_size: Optional[int] = None,
        chunk_overlap: Optional[int] = None,
    ):
        settings = get_settings()
        self.chunk_size = chunk_size or settings.CHUNK_SIZE
        self.chunk_overlap = chunk_overlap or settings.CHUNK_OVERLAP
        
        # Token counter
        self.tokenizer = tiktoken.get_encoding("cl100k_base")
        
        # Text splitter
        self.splitter = RecursiveTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            separators=[
                "\n\n\n",  # Section breaks
                "\n\n",    # Paragraph breaks
                "\n",      # Line breaks
                ". ",      # Sentences
                ", ",      # Clauses
                " ",       # Words
                ""         # Characters
            ]
        )
    
    def _count_tokens(self, text: str) -> int:
        """Count tokens in text."""
        return len(self.tokenizer.encode(text))
    
    def _generate_chunk_id(self, ticker: str, year: str, index: int) -> str:
        """Generate unique chunk ID."""
        return f"{ticker}_{year}_chunk_{index:04d}"
    
    def chunk_filing(self, filing: ExtractedFiling) -> List[Chunk]:
        """
        Chunk an entire filing.
        
        Args:
            filing: Extracted SEC filing
            
        Returns:
            List of chunks with metadata
        """
        chunks = []
        chunk_index = 0
        
        logger.info(
            "chunking_filing",
            ticker=filing.ticker,
            year=filing.year,
            sections=len(filing.sections)
        )
        
        for section in filing.sections:
            section_chunks = self._chunk_section(
                section=section,
                filing=filing,
                start_index=chunk_index
            )
            chunks.extend(section_chunks)
            chunk_index += len(section_chunks)
        
        # Update total chunks in metadata
        for chunk in chunks:
            chunk.metadata["total_chunks"] = len(chunks)
        
        logger.info(
            "chunking_complete",
            ticker=filing.ticker,
            year=filing.year,
            total_chunks=len(chunks)
        )
        
        return chunks
    
    def _chunk_section(
        self,
        section: ExtractedSection,
        filing: ExtractedFiling,
        start_index: int
    ) -> List[Chunk]:
        """Chunk a single section."""
        chunks = []
        
        # Split section content
        texts = self.splitter.split_text(section.content)
        
        for i, text in enumerate(texts):
            chunk_id = self._generate_chunk_id(
                filing.ticker,
                filing.year,
                start_index + i
            )
            
            metadata = {
                # Document info
                "ticker": filing.ticker,
                "year": filing.year,
                "company_name": filing.company_name,
                "filing_date": filing.filing_date,
                "source_file": filing.filepath,
                
                # Section info
                "section_title": section.title,
                "section_number": section.section_number,
                
                # Chunk info
                "chunk_index": start_index + i,
                "chunk_in_section": i,
                "total_in_section": len(texts),
            }
            
            chunks.append(Chunk(
                id=chunk_id,
                text=text,
                metadata=metadata,
                token_count=self._count_tokens(text)
            ))
        
        return chunks
    
    def chunk_text(
        self,
        text: str,
        ticker: str,
        year: str,
        section_title: str = "Unknown"
    ) -> List[Chunk]:
        """Chunk raw text with basic metadata."""
        texts = self.splitter.split_text(text)
        chunks = []
        
        for i, chunk_text in enumerate(texts):
            chunk_id = self._generate_chunk_id(ticker, year, i)
            
            chunks.append(Chunk(
                id=chunk_id,
                text=chunk_text,
                metadata={
                    "ticker": ticker,
                    "year": year,
                    "section_title": section_title,
                    "chunk_index": i,
                    "total_chunks": len(texts),
                },
                token_count=self._count_tokens(chunk_text)
            ))
        
        return chunks


def chunk_filing(filing: ExtractedFiling) -> List[Chunk]:
    """Convenience function to chunk a filing."""
    chunker = SECChunker()
    return chunker.chunk_filing(filing)