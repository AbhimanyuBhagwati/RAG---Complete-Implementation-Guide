#!/usr/bin/env python3
"""
Inspect the HTML structure to understand section detection issues.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from bs4 import BeautifulSoup
import re

def inspect_html():
    """Look at the HTML structure of an Apple filing."""
    
    html_file = Path("data/sec_filings/AAPL_2023_10K.html")
    
    if not html_file.exists():
        print(f"❌ File not found: {html_file}")
        return
    
    print("🔍 Inspecting AAPL 2023 10-K HTML Structure\n")
    print("=" * 70)
    
    with open(html_file, 'r', encoding='utf-8', errors='ignore') as f:
        html = f.read()
    
    soup = BeautifulSoup(html, 'lxml')
    
    # Look for section headers
    print("\n📋 Searching for Section Headers (first 20 matches):\n")
    
    # Get all text
    text = soup.get_text()
    
    # Search for Item patterns
    item_pattern = re.compile(r'(item\s*\d+[a-z]?[.\s:]*[^\n]{0,100})', re.IGNORECASE)
    
    matches = item_pattern.findall(text)[:20]
    
    for i, match in enumerate(matches, 1):
        print(f"{i:2d}. {match[:80]}")
    
    print("\n" + "=" * 70)
    print("\n📊 Looking for Revenue Data:\n")
    
    # Search for revenue mentions
    revenue_pattern = re.compile(r'.{0,100}(revenue|net sales|total net sales).{0,100}', re.IGNORECASE)
    revenue_matches = revenue_pattern.findall(text)[:5]
    
    for i, match in enumerate(revenue_matches, 1):
        print(f"{i}. ...{match}...")
    
    print("\n" + "=" * 70)
    print("\n💡 Analysis:")
    print(f"   Total file size: {len(html):,} characters")
    print(f"   Text content: {len(text):,} characters")
    print(f"   Item mentions found: {len(matches)}")
    
    # Check if specific sections exist
    has_item_7 = bool(re.search(r'item\s*7[.\s:].*management', text, re.IGNORECASE))
    has_item_8 = bool(re.search(r'item\s*8[.\s:].*financial\s*statements', text, re.IGNORECASE))
    
    print(f"\n   ✓ Item 7 (MD&A) found: {'YES' if has_item_7 else 'NO'}")
    print(f"   ✓ Item 8 (Financial Statements) found: {'YES' if has_item_8 else 'NO'}")

if __name__ == "__main__":
    inspect_html()