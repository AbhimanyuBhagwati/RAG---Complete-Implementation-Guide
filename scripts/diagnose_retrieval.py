#!/usr/bin/env python3
"""
Diagnose retrieval issues - see what ChromaDB is actually returning.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.vector_store.chroma_store import get_vector_store
from src.embeddings.local_embeddings import get_embedder

def diagnose_retrieval():
    """Check what sections are actually being retrieved."""
    print("🔍 Diagnosing Retrieval System\n")
    print("=" * 70)
    
    store = get_vector_store()
    embedder = get_embedder()
    
    print(f"📊 Total documents in ChromaDB: {store.count()}")
    
    # Test queries
    queries = [
        "What is Apple's revenue?",
        "Tesla risk factors",
        "Microsoft cloud revenue"
    ]
    
    for query in queries:
        print(f"\n{'=' * 70}")
        print(f"Query: {query}")
        print("-" * 70)
        
        # Get embedding
        query_emb = embedder.embed_query(query)
        
        # Search with filter for specific company
        ticker = None
        if "apple" in query.lower():
            ticker = "AAPL"
        elif "tesla" in query.lower():
            ticker = "TSLA"
        elif "microsoft" in query.lower():
            ticker = "MSFT"
        
        filter_meta = {"ticker": ticker} if ticker else None
        
        # Get top 20 results
        results = store.search(query_emb, top_k=20, filter_metadata=filter_meta)
        
        print(f"\nTop 20 Sections Retrieved (before reranking):")
        print()
        
        section_counts = {}
        for i, r in enumerate(results, 1):
            section = r.metadata.get('section_title', 'Unknown')
            ticker = r.metadata.get('ticker', 'Unknown')
            year = r.metadata.get('year', 'Unknown')
            score = r.score
            
            # Count sections
            section_counts[section] = section_counts.get(section, 0) + 1
            
            print(f"[{i:2d}] Score: {score:.4f} | {ticker} {year} | {section}")
            if i <= 3:
                # Show snippet for top 3
                print(f"     {r.text[:100]}...")
        
        print(f"\n📊 Section Distribution:")
        for section, count in sorted(section_counts.items(), key=lambda x: -x[1]):
            print(f"   {section}: {count} results")
    
    print("\n" + "=" * 70)
    print("\n🔍 Diagnosis Complete!")
    print("\nWhat to look for:")
    print("  ✅ GOOD: Top results should be Item 7 (MD&A) or Item 8 (Financial)")
    print("  ❌ BAD: Top results are Item 14 (Principal Accountant) or Item 15 (Exhibits)")
    print("\nIf results are bad, the problem is in the embeddings or chunking,")
    print("not in the reranker!")

if __name__ == "__main__":
    diagnose_retrieval()