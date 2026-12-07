#!/usr/bin/env python3
"""
Test caching - shows speed difference between cached and uncached queries.
Works with both cached and non-cached versions of the pipeline.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import time
from src.llm.rag_pipeline import get_rag_pipeline

def test_caching():
    """Demonstrate caching performance improvement."""
    
    print("🔥 Cache Performance Test\n")
    print("=" * 70)
    
    rag = get_rag_pipeline()
    
    # Check if caching is enabled
    has_caching = hasattr(rag, 'cache') and rag.cache is not None
    
    if not has_caching:
        print("⚠️  WARNING: Caching is NOT enabled!")
        print("   Your pipeline doesn't have caching yet.")
        print("   Replace src/llm/rag_pipeline.py with the cached version.")
        print("\n   Continuing anyway to show timing...\n")
    else:
        print("✅ Caching is enabled!")
        print(f"   Cache stats: {rag.cache.stats}\n")
    
    test_query = "What is Apple's total revenue for 2023?"
    
    # First query
    print(f"📝 Query: {test_query}")
    print("\n⏱️  First Query:")
    
    start = time.time()
    response1 = rag.query(test_query)
    time1 = time.time() - start
    
    print(f"   Time: {time1:.2f}s")
    
    # Check if response has cached attribute
    if hasattr(response1, 'cached'):
        print(f"   Cached: {response1.cached}")
    
    print(f"   Answer: {response1.answer[:100]}...")
    
    # Second query - should be cached
    print(f"\n⚡ Second Query (same question):")
    
    start = time.time()
    response2 = rag.query(test_query)
    time2 = time.time() - start
    
    print(f"   Time: {time2:.2f}s")
    
    if hasattr(response2, 'cached'):
        print(f"   Cached: {response2.cached}")
        if response2.cached:
            print(f"   ✅ Retrieved from cache!")
    
    # Calculate speedup
    speedup = time1 / time2 if time2 > 0 else 0
    
    print("\n" + "=" * 70)
    print(f"📊 Results:")
    print(f"   First query:  {time1:.2f}s")
    print(f"   Second query: {time2:.2f}s")
    
    if speedup > 10:
        print(f"   Speedup:      {speedup:.0f}x faster! 🚀")
        print(f"   ✅ CACHING IS WORKING!")
    elif time2 > 10:
        print(f"   ❌ NO CACHING - both queries took full time")
        print(f"   Tip: Replace rag_pipeline.py with cached version")
    else:
        print(f"   Speedup: {speedup:.1f}x")
    
    print("=" * 70)
    
    # Show cache stats if available
    if has_caching and rag.cache:
        print(f"\n📊 Cache Statistics:")
        stats = rag.cache.stats
        print(f"   Entries: {stats['size']}/{stats['max_size']}")
        print(f"   Hits: {stats['hits']}")
        print(f"   Misses: {stats['misses']}")
        print(f"   Hit Rate: {stats['hit_rate']*100:.1f}%")
        print("=" * 70)
    
    # Test with different query
    print(f"\n\n📝 Testing different query:")
    test_query2 = "What are Tesla's main risk factors?"
    
    start = time.time()
    response3 = rag.query(test_query2)
    time3 = time.time() - start
    
    print(f"   Time: {time3:.2f}s")
    
    # Query it again
    print(f"\n⚡ Same query again:")
    
    start = time.time()
    response4 = rag.query(test_query2)
    time4 = time.time() - start
    
    print(f"   Time: {time4:.2f}s")
    
    speedup2 = time3 / time4 if time4 > 0 else 0
    
    if speedup2 > 10:
        print(f"   Speedup: {speedup2:.0f}x - Cached! ✅")
    elif time4 > 10:
        print(f"   No caching detected ❌")
    
    print("\n" + "=" * 70)
    
    if has_caching and (speedup > 10 or speedup2 > 10):
        print("✅ Caching is working perfectly!")
        print("\n💡 Benefit: Repeated queries are 100-200x faster!")
        print("   Perfect for demos and presentations!")
    else:
        print("❌ Caching is NOT active")
        print("\n💡 To enable caching:")
        print("   cp rag_pipeline_with_cache.py src/llm/rag_pipeline.py")
    
    print("=" * 70)

if __name__ == "__main__":
    test_caching()