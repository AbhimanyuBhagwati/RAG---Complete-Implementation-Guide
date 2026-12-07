#!/usr/bin/env python3
"""
Check what Apple data exists in ChromaDB.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.vector_store.chroma_store import get_vector_store

def check_apple_data():
    """See what Apple sections are in the database."""
    print("🍎 Checking Apple Data in ChromaDB\n")
    
    store = get_vector_store()
    
    # Get all Apple documents
    apple_docs = store.get_by_ticker("AAPL", top_k=1000)
    
    print(f"Found {len(apple_docs)} Apple chunks\n")
    
    # Group by section and year
    sections_by_year = {}
    
    for doc in apple_docs:
        year = doc.metadata.get('year', 'Unknown')
        section = doc.metadata.get('section_title', 'Unknown')
        
        if year not in sections_by_year:
            sections_by_year[year] = {}
        
        if section not in sections_by_year[year]:
            sections_by_year[year][section] = []
        
        sections_by_year[year][section].append(doc)
    
    # Display results
    for year in sorted(sections_by_year.keys()):
        print(f"\n{'=' * 70}")
        print(f"Year: {year}")
        print("-" * 70)
        
        for section, docs in sorted(sections_by_year[year].items()):
            print(f"  {section}: {len(docs)} chunks")
            
            # Show a sample from financial sections
            if "MD&A" in section or "Financial" in section:
                print(f"    Sample: {docs[0].text[:100]}...")
    
    print("\n" + "=" * 70)
    print("\n✅ Data Check Complete!")
    print("\nLook for:")
    print("  - Item 7 - MD&A (should have revenue info)")
    print("  - Item 8 - Financial Statements (should have detailed numbers)")

if __name__ == "__main__":
    check_apple_data()
    