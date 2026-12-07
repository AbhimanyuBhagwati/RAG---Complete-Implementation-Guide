#!/usr/bin/env python3
"""
Show EXACTLY what context the LLM is seeing for Apple revenue query.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.retrieval.query_engine import get_query_engine

def show_context():
    """Show the exact context being sent to the LLM."""
    
    engine = get_query_engine()
    
    query = "What is Apple's total revenue for 2023?"
    
    print(f"🔍 Query: {query}\n")
    print("=" * 70)
    
    # Get the results
    results = engine.retrieve(query, top_k=5)
    
    print(f"\n📦 Retrieved {len(results)} chunks\n")
    
    # Show each chunk EXACTLY as the LLM sees it
    for i, result in enumerate(results, 1):
        print(f"\n{'=' * 70}")
        print(f"CHUNK {i}: {result.ticker} {result.year} - {result.section}")
        print(f"Score: {result.score:.4f}")
        print("=" * 70)
        print("\nEXACT TEXT SENT TO LLM:")
        print("-" * 70)
        print(result.text)
        print("-" * 70)
        
        # Look for revenue numbers
        has_revenue = any(word in result.text.lower() for word in ['revenue', 'sales', 'net sales'])
        has_numbers = any(char.isdigit() for char in result.text)
        has_dollar = '$' in result.text
        
        print(f"\nContent Analysis:")
        print(f"  ✓ Contains 'revenue/sales': {has_revenue}")
        print(f"  ✓ Contains numbers: {has_numbers}")
        print(f"  ✓ Contains $ signs: {has_dollar}")
    
    print("\n" + "=" * 70)
    print("\n💡 This is EXACTLY what the LLM sees.")
    print("If you see revenue numbers above, the LLM should find them!")

if __name__ == "__main__":
    show_context()