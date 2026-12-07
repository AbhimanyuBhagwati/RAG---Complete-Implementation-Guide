import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.retrieval.query_engine import QueryEngine


def test_retrieval():
    """Test retrieval with sample queries."""
    
    print("🔍 Initializing Query Engine...")
    engine = QueryEngine()
    
    # Test queries
    test_queries = [
        "What is Apple's total revenue?",
        "Tesla's risk factors related to manufacturing",
        "Microsoft cloud computing business",
        "Amazon AWS revenue growth",
        "Compare R&D spending across tech companies",
    ]
    
    print("\n" + "="*60)
    print("Testing Retrieval Pipeline")
    print("="*60)
    
    for query in test_queries:
        print(f"\n📝 Query: {query}")
        print("-" * 40)
        
        results = engine.retrieve(query, top_k=3)
        
        if not results:
            print("   No results found")
            continue
        
        for i, result in enumerate(results, 1):
            print(f"\n   [{i}] {result.ticker} {result.year} - {result.section}")
            print(f"       Score: {result.score:.4f}")
            print(f"       Text: {result.text[:150]}...")
    
    print("\n" + "="*60)
    print("✅ Retrieval Test Complete!")
    print("="*60)


if __name__ == "__main__":
    test_retrieval()
