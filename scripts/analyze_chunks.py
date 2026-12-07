#!/usr/bin/env python3
"""
Analyze chunking quality and suggest improvements.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import json
from collections import defaultdict

def analyze_chunks():
    """Analyze chunk quality metrics."""
    
    chunks_file = Path("data/chunks/all_chunks.json")
    
    if not chunks_file.exists():
        print("❌ Chunks file not found!")
        return
    
    with open(chunks_file) as f:
        chunks = json.load(f)
    
    print("📊 Chunk Quality Analysis\n")
    print("=" * 70)
    
    # Basic stats
    total_chunks = len(chunks)
    total_tokens = sum(c['token_count'] for c in chunks)
    avg_tokens = total_tokens / total_chunks
    
    print(f"\n📦 Basic Statistics:")
    print(f"   Total chunks: {total_chunks:,}")
    print(f"   Total tokens: {total_tokens:,}")
    print(f"   Average tokens per chunk: {avg_tokens:.1f}")
    
    # Token distribution
    token_counts = [c['token_count'] for c in chunks]
    token_counts.sort()
    
    print(f"\n📏 Token Distribution:")
    print(f"   Min: {min(token_counts)}")
    print(f"   25th percentile: {token_counts[len(token_counts)//4]}")
    print(f"   Median: {token_counts[len(token_counts)//2]}")
    print(f"   75th percentile: {token_counts[3*len(token_counts)//4]}")
    print(f"   Max: {max(token_counts)}")
    
    # Check for very small chunks (might be low quality)
    small_chunks = [c for c in chunks if c['token_count'] < 100]
    print(f"\n⚠️  Small chunks (<100 tokens): {len(small_chunks)} ({len(small_chunks)/total_chunks*100:.1f}%)")
    
    if small_chunks:
        print(f"   Examples:")
        for chunk in small_chunks[:3]:
            ticker = chunk['metadata']['ticker']
            section = chunk['metadata']['section_title']
            print(f"   - {ticker} {section}: {chunk['token_count']} tokens")
    
    # Check for very large chunks (might need splitting)
    large_chunks = [c for c in chunks if c['token_count'] > 800]
    print(f"\n📈 Large chunks (>800 tokens): {len(large_chunks)} ({len(large_chunks)/total_chunks*100:.1f}%)")
    
    # Chunks by section
    sections = defaultdict(int)
    for chunk in chunks:
        section = chunk['metadata']['section_title']
        sections[section] += 1
    
    print(f"\n📂 Top 10 Sections by Chunk Count:")
    for section, count in sorted(sections.items(), key=lambda x: -x[1])[:10]:
        print(f"   {section}: {count} chunks")
    
    # Chunks by company
    companies = defaultdict(int)
    for chunk in chunks:
        ticker = chunk['metadata']['ticker']
        companies[ticker] += 1
    
    print(f"\n🏢 Chunks by Company:")
    for ticker, count in sorted(companies.items()):
        print(f"   {ticker}: {count} chunks")
    
    # Quality recommendations
    print(f"\n💡 Recommendations:")
    
    if avg_tokens < 300:
        print(f"   ⚠️  Average chunk size is small ({avg_tokens:.0f} tokens)")
        print(f"      Consider increasing CHUNK_SIZE in settings.py to 1200-1500")
    
    if len(small_chunks) > total_chunks * 0.1:
        print(f"   ⚠️  Many small chunks ({len(small_chunks)/total_chunks*100:.1f}%)")
        print(f"      These might be headers or noise - consider filtering")
    
    if len(large_chunks) > total_chunks * 0.05:
        print(f"   ⚠️  Some very large chunks ({len(large_chunks)})")
        print(f"      Consider reducing CHUNK_SIZE for more granular retrieval")
    
    print("\n" + "=" * 70)
    print("\n✅ Analysis complete!")

if __name__ == "__main__":
    analyze_chunks()