# src/api/routes/metadata.py
"""
Metadata API endpoints - get information about the database itself.
This solves the problem where RAG can't answer questions about the data structure.
"""
from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
import structlog
from collections import defaultdict

from src.vector_store.chroma_store import get_vector_store

logger = structlog.get_logger()

router = APIRouter(prefix="/metadata", tags=["metadata"])


@router.get("/companies")
async def get_companies():
    """
    Get all companies in the database.
    
    Returns:
        List of companies with their tickers and document counts
    """
    try:
        store = get_vector_store()
        
        # Get all documents
        all_docs = store.collection.get(
            limit=20000,  # Adjust if you have more
            include=['metadatas']
        )
        
        # Count documents per company
        company_stats = defaultdict(lambda: {
            'ticker': '',
            'company_name': '',
            'years': set(),
            'document_count': 0
        })
        
        for metadata in all_docs['metadatas']:
            ticker = metadata.get('ticker', 'UNKNOWN')
            year = metadata.get('year', 'UNKNOWN')
            company_name = metadata.get('company_name', ticker)
            
            company_stats[ticker]['ticker'] = ticker
            company_stats[ticker]['company_name'] = company_name
            company_stats[ticker]['years'].add(year)
            company_stats[ticker]['document_count'] += 1
        
        # Format response
        companies = []
        for ticker, stats in sorted(company_stats.items()):
            companies.append({
                'ticker': stats['ticker'],
                'company_name': stats['company_name'],
                'years': sorted(list(stats['years'])),
                'document_count': stats['document_count']
            })
        
        return {
            'total_companies': len(companies),
            'companies': companies
        }
        
    except Exception as e:
        logger.error("get_companies_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/years")
async def get_years():
    """
    Get all years available in the database.
    
    Returns:
        List of years with document counts
    """
    try:
        store = get_vector_store()
        
        all_docs = store.collection.get(
            limit=20000,
            include=['metadatas']
        )
        
        year_stats = defaultdict(int)
        
        for metadata in all_docs['metadatas']:
            year = metadata.get('year', 'UNKNOWN')
            year_stats[year] += 1
        
        years = [
            {'year': year, 'document_count': count}
            for year, count in sorted(year_stats.items())
        ]
        
        return {
            'total_years': len(years),
            'years': years
        }
        
    except Exception as e:
        logger.error("get_years_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats")
async def get_database_stats():
    """
    Get overall database statistics.
    
    Returns:
        Complete stats about the database
    """
    try:
        store = get_vector_store()
        
        all_docs = store.collection.get(
            limit=20000,
            include=['metadatas']
        )
        
        # Collect stats
        tickers = set()
        years = set()
        sections = set()
        
        for metadata in all_docs['metadatas']:
            tickers.add(metadata.get('ticker', 'UNKNOWN'))
            years.add(metadata.get('year', 'UNKNOWN'))
            section = metadata.get('section_title', 'UNKNOWN')
            if section != 'UNKNOWN':
                sections.add(section)
        
        return {
            'total_documents': store.count(),
            'total_companies': len(tickers),
            'total_years': len(years),
            'total_sections': len(sections),
            'companies': sorted(list(tickers)),
            'years': sorted(list(years)),
            'sections': sorted(list(sections))[:20]  # Limit for readability
        }
        
    except Exception as e:
        logger.error("get_stats_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/company/{ticker}")
async def get_company_details(ticker: str):
    """
    Get detailed information about a specific company.
    
    Args:
        ticker: Company ticker symbol (e.g., 'AAPL')
    
    Returns:
        Detailed company information
    """
    try:
        store = get_vector_store()
        
        # Get documents for this ticker
        results = store.collection.get(
            where={"ticker": ticker.upper()},
            limit=10000,
            include=['metadatas']
        )
        
        if not results['ids']:
            raise HTTPException(status_code=404, detail=f"Company {ticker} not found")
        
        # Collect info
        years = set()
        sections = set()
        company_name = ''
        
        for metadata in results['metadatas']:
            years.add(metadata.get('year', 'UNKNOWN'))
            section = metadata.get('section_title', '')
            if section:
                sections.add(section)
            if not company_name:
                company_name = metadata.get('company_name', ticker)
        
        return {
            'ticker': ticker.upper(),
            'company_name': company_name,
            'document_count': len(results['ids']),
            'years_available': sorted(list(years)),
            'sections_available': sorted(list(sections))
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("get_company_details_failed", ticker=ticker, error=str(e))
        raise HTTPException(status_code=500, detail=str(e))