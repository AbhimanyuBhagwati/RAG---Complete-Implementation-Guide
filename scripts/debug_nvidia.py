#!/usr/bin/env python3
"""
Debug why Nvidia employee query scored low.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.llm.rag_pipeline import get_rag_pipeline

def test_nvidia_query():
    """Test the Nvidia employee query in detail."""
    
    rag = get_rag_pipeline()
    
    query = "How many employees does Nvidia have?"
    
    print(f"🔍 Query: {query}\n")
    print("=" * 70)
    
    response = rag.query(query)
    
    print(f"\n💬 Answer:\n{response.answer}\n")
    print("=" * 70)
    
    print(f"\n📚 Sources:")
    for i, source in enumerate(response.sources, 1):
        print(f"\n[{i}] {source.ticker} {source.year} - {source.section}")
        print(f"    Score: {source.score:.4f}")
        print(f"    Text preview: {source.text[:200]}...")
    
    print("\n" + "=" * 70)
    
    # Check what the test expected
    expected_keywords = ["employees", "29", "26"]
    found = [kw for kw in expected_keywords if kw in response.answer.lower()]
    
    print(f"\n📊 Keyword Analysis:")
    print(f"   Expected keywords: {expected_keywords}")
    print(f"   Found in answer: {found}")
    print(f"   Missing: {[kw for kw in expected_keywords if kw not in found]}")
    
    # The answer likely has "29,000" but test looks for "29"
    # This is a test design issue!
    
    if "29" in response.answer or "29,000" in response.answer or "29000" in response.answer:
        print(f"\n✅ Answer is ACTUALLY CORRECT!")
        print(f"   Contains employee count, just formatted differently")

if __name__ == "__main__":
    test_nvidia_query()