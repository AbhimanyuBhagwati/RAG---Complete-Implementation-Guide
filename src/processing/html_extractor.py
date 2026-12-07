# src/processing/html_extractor.py
"""
IMPROVED: Extract text and tables from SEC 10-K HTML filings.
Better section detection for proper data organization.
"""
from bs4 import BeautifulSoup
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from pathlib import Path
import re
import json
import structlog

logger = structlog.get_logger()


@dataclass
class ExtractedSection:
    """A section from a 10-K filing."""
    title: str
    content: str
    section_number: Optional[str] = None
    page_number: Optional[int] = None
    tables: List[Dict] = field(default_factory=list)


@dataclass
class ExtractedFiling:
    """Complete extracted 10-K filing."""
    ticker: str
    year: str
    company_name: str
    filing_date: str
    filepath: str
    sections: List[ExtractedSection]
    full_text: str
    metadata: Dict
    
    @property
    def total_chars(self) -> int:
        return len(self.full_text)
    
    @property
    def total_sections(self) -> int:
        return len(self.sections)


class SECHTMLExtractor:
    """
    Extract structured content from SEC 10-K HTML filings.
    IMPROVED: Better section boundary detection.
    """
    
    def __init__(self):
        # Compile all possible section header patterns
        self.section_patterns = self._build_section_patterns()
    
    def _build_section_patterns(self) -> List[Tuple[re.Pattern, str]]:
        """Build comprehensive section patterns."""
        # Standard 10-K sections with flexible matching
        patterns = [
            # Part I
            (r'item\s*1\s*[\.\s:-]*\s*business', 'Item 1 - Business'),
            (r'item\s*1a\s*[\.\s:-]*\s*risk\s*factors', 'Item 1A - Risk Factors'),
            (r'item\s*1b\s*[\.\s:-]*\s*unresolved\s*staff', 'Item 1B - Unresolved Staff Comments'),
            (r'item\s*1c\s*[\.\s:-]*\s*cybersecurity', 'Item 1C - Cybersecurity'),
            (r'item\s*2\s*[\.\s:-]*\s*properties', 'Item 2 - Properties'),
            (r'item\s*3\s*[\.\s:-]*\s*legal\s*proceedings', 'Item 3 - Legal Proceedings'),
            (r'item\s*4\s*[\.\s:-]*\s*mine\s*safety', 'Item 4 - Mine Safety'),
            
            # Part II - THE IMPORTANT ONES!
            (r'item\s*5\s*[\.\s:-]*\s*market', 'Item 5 - Market Information'),
            (r'item\s*6\s*[\.\s:-]*', 'Item 6 - Selected Financial Data'),
            (r'item\s*7\s*[\.\s:-]*\s*management', 'Item 7 - MD&A'),
            (r'item\s*7a\s*[\.\s:-]*\s*quantitative', 'Item 7A - Quantitative Disclosures'),
            (r'item\s*8\s*[\.\s:-]*\s*financial\s*statements', 'Item 8 - Financial Statements'),
            (r'item\s*9\s*[\.\s:-]*\s*changes', 'Item 9 - Changes and Disagreements'),
            (r'item\s*9a\s*[\.\s:-]*\s*controls', 'Item 9A - Controls and Procedures'),
            (r'item\s*9b\s*[\.\s:-]*\s*other\s*information', 'Item 9B - Other Information'),
            (r'item\s*9c\s*[\.\s:-]*', 'Item 9C - Foreign Jurisdictions'),
            
            # Part III
            (r'item\s*10\s*[\.\s:-]*\s*directors', 'Item 10 - Directors and Officers'),
            (r'item\s*11\s*[\.\s:-]*\s*executive\s*compensation', 'Item 11 - Executive Compensation'),
            (r'item\s*12\s*[\.\s:-]*\s*security\s*ownership', 'Item 12 - Security Ownership'),
            (r'item\s*13\s*[\.\s:-]*\s*certain\s*relationships', 'Item 13 - Certain Relationships'),
            
            # Part IV
            (r'item\s*14\s*[\.\s:-]*\s*principal\s*accountant', 'Item 14 - Principal Accountant'),
            (r'item\s*15\s*[\.\s:-]*\s*exhibit', 'Item 15 - Exhibits'),
            (r'item\s*16\s*[\.\s:-]*', 'Item 16 - Form 10-K Summary'),
        ]
        
        return [(re.compile(p, re.IGNORECASE), name) for p, name in patterns]
    
    def extract(self, filepath: str | Path) -> ExtractedFiling:
        """
        Extract content from a SEC 10-K HTML filing.
        """
        filepath = Path(filepath)
        if not filepath.exists():
            raise FileNotFoundError(f"Filing not found: {filepath}")
        
        # Parse filename
        filename = filepath.stem
        parts = filename.split("_")
        ticker = parts[0] if len(parts) > 0 else "UNKNOWN"
        year = parts[1] if len(parts) > 1 else "UNKNOWN"
        
        logger.info("extracting_filing", filepath=str(filepath), ticker=ticker, year=year)
        
        # Read HTML
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            html_content = f.read()
        
        soup = BeautifulSoup(html_content, 'lxml')
        
        # Extract metadata
        company_name = self._extract_company_name(soup, ticker)
        filing_date = self._extract_filing_date(soup)
        
        # Clean up
        for element in soup(['script', 'style', 'meta', 'link']):
            element.decompose()
        
        # Extract tables
        tables = self._extract_tables(soup)
        
        # Get full text
        full_text = self._extract_text(soup)
        
        # Identify sections - IMPROVED!
        sections = self._identify_sections_improved(full_text, tables)
        
        result = ExtractedFiling(
            ticker=ticker,
            year=year,
            company_name=company_name,
            filing_date=filing_date,
            filepath=str(filepath),
            sections=sections,
            full_text=full_text,
            metadata={
                "source": "SEC EDGAR",
                "form_type": "10-K",
                "ticker": ticker,
                "year": year,
                "company_name": company_name,
                "total_tables": len(tables),
            }
        )
        
        logger.info(
            "extraction_complete",
            ticker=ticker,
            year=year,
            sections=len(sections),
            chars=len(full_text)
        )
        
        return result
    
    def _extract_company_name(self, soup: BeautifulSoup, default: str) -> str:
        """Extract company name."""
        patterns = [
            soup.find(string=re.compile(r"COMPANY:\s*(.+)", re.I)),
            soup.find("company-name"),
        ]
        
        for pattern in patterns:
            if pattern:
                text = pattern.get_text() if hasattr(pattern, 'get_text') else str(pattern)
                text = re.sub(r"COMPANY:\s*", "", text, flags=re.I).strip()
                if text and len(text) < 200:
                    return text
        return default
    
    def _extract_filing_date(self, soup: BeautifulSoup) -> str:
        """Extract filing date."""
        date_patterns = [
            r"FILED AS OF DATE:\s*(\d{8})",
            r"CONFORMED PERIOD OF REPORT:\s*(\d{8})",
            r"(\d{4}-\d{2}-\d{2})",
        ]
        
        text = soup.get_text()[:5000]
        for pattern in date_patterns:
            match = re.search(pattern, text)
            if match:
                date_str = match.group(1)
                if len(date_str) == 8:
                    return f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:]}"
                return date_str
        return "Unknown"
    
    def _extract_tables(self, soup: BeautifulSoup) -> List[Dict]:
        """Extract tables."""
        tables = []
        for i, table in enumerate(soup.find_all('table')):
            try:
                rows = []
                headers = []
                
                header_row = table.find('tr')
                if header_row:
                    headers = [th.get_text(strip=True) for th in header_row.find_all(['th', 'td'])]
                
                for row in table.find_all('tr')[1:]:
                    cells = [td.get_text(strip=True) for td in row.find_all(['td', 'th'])]
                    if any(cells):
                        rows.append(cells)
                
                if rows:
                    tables.append({
                        "index": i,
                        "headers": headers,
                        "rows": rows[:50],
                        "row_count": len(rows),
                    })
            except Exception as e:
                logger.warning("table_extraction_failed", index=i, error=str(e))
        
        return tables
    
    def _extract_text(self, soup: BeautifulSoup) -> str:
        """Extract clean text."""
        text = soup.get_text(separator='\n')
        
        lines = []
        for line in text.split('\n'):
            line = line.strip()
            if line:
                line = ' '.join(line.split())
                lines.append(line)
        
        text = '\n'.join(lines)
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        return text
    
    def _identify_sections_improved(self, text: str, tables: List[Dict]) -> List[ExtractedSection]:
        """
        IMPROVED section identification with better boundary detection.
        """
        # Find all section markers
        section_markers = []
        
        for pattern, section_name in self.section_patterns:
            for match in pattern.finditer(text):
                start_pos = match.start()
                match_text = match.group()
                
                section_markers.append({
                    "name": section_name,
                    "start": start_pos,
                    "match_text": match_text,
                    "priority": self._get_section_priority(section_name)
                })
        
        if not section_markers:
            logger.warning("no_sections_found", fallback="using full document")
            return [ExtractedSection(
                title="Full Document",
                content=text,
            )]
        
        # Sort by position
        section_markers.sort(key=lambda x: x["start"])
        
        # Remove duplicates - keep the one with highest priority
        unique_sections = []
        seen_positions = {}
        
        for marker in section_markers:
            pos_key = marker["start"] // 100  # Group nearby positions
            
            if pos_key not in seen_positions:
                seen_positions[pos_key] = marker
                unique_sections.append(marker)
            elif marker["priority"] > seen_positions[pos_key]["priority"]:
                # Replace with higher priority match
                unique_sections.remove(seen_positions[pos_key])
                seen_positions[pos_key] = marker
                unique_sections.append(marker)
        
        # Re-sort after deduplication
        unique_sections.sort(key=lambda x: x["start"])
        
        # Extract section content
        sections = []
        for i, marker in enumerate(unique_sections):
            start = marker["start"]
            
            # Find end position
            if i + 1 < len(unique_sections):
                end = unique_sections[i + 1]["start"]
            else:
                end = len(text)
            
            content = text[start:end].strip()
            
            # Skip tiny sections
            if len(content) < 100:
                continue
            
            # Extract section number
            section_num = None
            num_match = re.match(r'item\s*(\d+[a-c]?)', marker["name"], re.IGNORECASE)
            if num_match:
                section_num = num_match.group(1).upper()
            
            sections.append(ExtractedSection(
                title=marker["name"],
                content=content,
                section_number=section_num,
                tables=[]
            ))
        
        logger.info("sections_identified", count=len(sections))
        return sections
    
    def _get_section_priority(self, section_name: str) -> int:
        """Assign priority to sections for deduplication."""
        # Higher priority = more specific/important
        priorities = {
            "Item 7 - MD&A": 10,
            "Item 8 - Financial Statements": 10,
            "Item 1A - Risk Factors": 9,
            "Item 1 - Business": 9,
            "Item 7A - Quantitative Disclosures": 8,
        }
        return priorities.get(section_name, 5)


def extract_filing(filepath: str | Path) -> ExtractedFiling:
    """Convenience function."""
    extractor = SECHTMLExtractor()
    return extractor.extract(filepath)