# src/retrieval/query_expander.py
"""
Query expansion to improve retrieval with synonyms and related terms.
"""
from typing import List, Set
import structlog

logger = structlog.get_logger()


class QueryExpander:
    """
    Expand queries with financial synonyms and related terms.
    Helps catch more relevant chunks.
    """
    
    # Financial term synonyms
    SYNONYMS = {
        'revenue': ['sales', 'net sales', 'total revenue', 'income', 'receipts'],
        'profit': ['earnings', 'net income', 'profit margin', 'operating income'],
        'costs': ['expenses', 'operating expenses', 'cost of revenue', 'expenditures'],
        'assets': ['holdings', 'property', 'investments'],
        'liabilities': ['debt', 'obligations', 'payables'],
        'growth': ['increase', 'expansion', 'rise', 'uptick'],
        'decline': ['decrease', 'drop', 'reduction', 'fall'],
        'risk': ['threat', 'challenge', 'concern', 'uncertainty', 'exposure'],
        'cloud': ['azure', 'aws', 'google cloud', 'cloud services', 'cloud computing'],
    }
    
    # Company name variations
    COMPANY_ALIASES = {
        'apple': ['AAPL', 'Apple Inc'],
        'microsoft': ['MSFT', 'Microsoft Corporation'],
        'tesla': ['TSLA', 'Tesla Inc'],
        'google': ['GOOGL', 'Alphabet', 'Alphabet Inc'],
        'amazon': ['AMZN', 'Amazon.com'],
        'nvidia': ['NVDA', 'NVIDIA Corporation'],
    }
    
    def expand_query(self, query: str, max_expansions: int = 3) -> str:
        """
        Expand query with synonyms and related terms.
        
        Args:
            query: Original query
            max_expansions: Maximum number of synonyms to add per term
            
        Returns:
            Expanded query string
        """
        query_lower = query.lower()
        words = query_lower.split()
        
        expanded_terms = set([query])  # Always include original
        
        # Add synonyms
        for term, synonyms in self.SYNONYMS.items():
            if term in query_lower:
                # Add top N synonyms
                for syn in synonyms[:max_expansions]:
                    expanded_terms.add(syn)
        
        # Add company aliases
        for company, aliases in self.COMPANY_ALIASES.items():
            if company in query_lower:
                for alias in aliases[:2]:  # Add ticker and formal name
                    expanded_terms.add(alias)
        
        # Create expanded query
        expanded = ' '.join(expanded_terms)
        
        logger.debug("query_expanded", original=query, expanded=expanded)
        
        return expanded
    
    def extract_filters(self, query: str) -> dict:
        """
        Extract ticker and year filters from query.
        
        Args:
            query: User query
            
        Returns:
            Dict with 'ticker' and 'year' if found
        """
        query_lower = query.lower()
        filters = {}
        
        # Extract ticker from company name
        for company, aliases in self.COMPANY_ALIASES.items():
            if company in query_lower or any(alias.lower() in query_lower for alias in aliases):
                # Use ticker symbol (first alias)
                filters['ticker'] = aliases[0]
                break
        
        # Extract year (look for 4-digit years)
        import re
        year_match = re.search(r'\b(20\d{2})\b', query)
        if year_match:
            filters['year'] = year_match.group(1)
        
        if filters:
            logger.debug("filters_extracted", query=query, filters=filters)
        
        return filters


# Singleton
_expander = None

def get_expander() -> QueryExpander:
    """Get or create query expander instance."""
    global _expander
    if _expander is None:
        _expander = QueryExpander()
    return _expander