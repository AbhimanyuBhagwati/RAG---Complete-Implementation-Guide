#!/usr/bin/env python3
"""
Comprehensive RAG performance tests.
Tests accuracy, speed, and retrieval quality.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import time
from src.llm.rag_pipeline import get_rag_pipeline
from src.retrieval.query_engine import get_query_engine

# Test cases with expected answers
TEST_CASES = [
    {
        "query": "What is Apple's total revenue for 2023?",
        "expected_keywords": ["383", "billion", "383285"],
        "expected_sections": ["Item 7", "Item 8"],
        "category": "financial_data"
    },
    {
        "query": "What are Tesla's main products?",
        "expected_keywords": ["model s", "model 3", "model x", "model y", "cybertruck"],
        "expected_sections": ["Item 1"],
        "category": "business"
    },
    {
        "query": "What are Microsoft's cloud services?",
        "expected_keywords": ["azure", "office 365", "dynamics"],
        "expected_sections": ["Item 1", "Item 7"],
        "category": "business"
    },
    {
        "query": "Compare Apple and Microsoft revenue in 2023",
        "expected_keywords": ["apple", "microsoft", "383", "245"],
        "expected_sections": ["Item 7", "Item 8"],
        "category": "comparison"
    },
    {
        "query": "What are Amazon's main risk factors?",
        "expected_keywords": ["risk", "competition", "regulation"],
        "expected_sections": ["Item 1A"],
        "category": "risk"
    },
    {
        "query": "How many employees does Nvidia have?",
        "expected_keywords": ["employees", "29", "26"],
        "expected_sections": ["Item 1"],
        "category": "factual"
    },
    {
        "query": "What is Google's advertising revenue?",
        "expected_keywords": ["advertising", "revenue", "google"],
        "expected_sections": ["Item 7", "Item 8"],
        "category": "financial_data"
    },
]


def test_retrieval_accuracy():
    """Test if we're retrieving the right sections."""
    print("🎯 Test 1: Retrieval Accuracy")
    print("=" * 70)
    
    engine = get_query_engine()
    
    scores = []
    
    for i, test in enumerate(TEST_CASES, 1):
        print(f"\n[{i}/{len(TEST_CASES)}] {test['query']}")
        
        results = engine.retrieve(test['query'], top_k=5)
        
        # Check if expected sections are in results
        retrieved_sections = [r.section for r in results]
        
        section_matches = sum(
            1 for expected in test['expected_sections']
            if any(expected in section for section in retrieved_sections)
        )
        
        score = section_matches / len(test['expected_sections'])
        scores.append(score)
        
        if score == 1.0:
            print(f"   ✅ Perfect! Found all expected sections")
        elif score > 0:
            print(f"   ⚠️  Partial ({score*100:.0f}%): Found some expected sections")
        else:
            print(f"   ❌ Miss: Wrong sections retrieved")
        
        print(f"   Retrieved: {retrieved_sections[0]}, {retrieved_sections[1]}")
    
    avg_score = sum(scores) / len(scores)
    print(f"\n{'=' * 70}")
    print(f"📊 Retrieval Accuracy: {avg_score*100:.1f}%")
    return avg_score


def test_answer_quality():
    """Test if answers contain expected information."""
    print("\n\n💬 Test 2: Answer Quality")
    print("=" * 70)
    
    rag = get_rag_pipeline()
    
    scores = []
    
    for i, test in enumerate(TEST_CASES, 1):
        print(f"\n[{i}/{len(TEST_CASES)}] {test['query']}")
        
        response = rag.query(test['query'])
        answer_lower = response.answer.lower()
        
        # Check if expected keywords are in answer
        keyword_matches = sum(
            1 for keyword in test['expected_keywords']
            if keyword.lower() in answer_lower
        )
        
        score = keyword_matches / len(test['expected_keywords'])
        scores.append(score)
        
        if score >= 0.5:
            print(f"   ✅ Good answer (contains {keyword_matches}/{len(test['expected_keywords'])} keywords)")
        else:
            print(f"   ⚠️  Weak answer (only {keyword_matches}/{len(test['expected_keywords'])} keywords)")
        
        print(f"   Preview: {answer_lower[:100]}...")
    
    avg_score = sum(scores) / len(scores)
    print(f"\n{'=' * 70}")
    print(f"📊 Answer Quality: {avg_score*100:.1f}%")
    return avg_score


def test_performance():
    """Test query speed."""
    print("\n\n⚡ Test 3: Performance")
    print("=" * 70)
    
    engine = get_query_engine()
    rag = get_rag_pipeline()
    
    # Test retrieval speed
    print(f"\n🔍 Retrieval Speed Test:")
    retrieval_times = []
    
    for test in TEST_CASES[:5]:  # Test first 5
        start = time.time()
        engine.retrieve(test['query'], top_k=5)
        elapsed = (time.time() - start) * 1000
        retrieval_times.append(elapsed)
    
    avg_retrieval = sum(retrieval_times) / len(retrieval_times)
    print(f"   Average: {avg_retrieval:.0f}ms")
    print(f"   Min: {min(retrieval_times):.0f}ms")
    print(f"   Max: {max(retrieval_times):.0f}ms")
    
    # Test end-to-end speed
    print(f"\n🤖 End-to-End Speed Test:")
    e2e_times = []
    
    for test in TEST_CASES[:3]:  # Test first 3 (LLM is slow)
        start = time.time()
        rag.query(test['query'])
        elapsed = (time.time() - start) * 1000
        e2e_times.append(elapsed)
    
    avg_e2e = sum(e2e_times) / len(e2e_times)
    print(f"   Average: {avg_e2e/1000:.1f}s")
    print(f"   Min: {min(e2e_times)/1000:.1f}s")
    print(f"   Max: {max(e2e_times)/1000:.1f}s")
    
    return avg_retrieval, avg_e2e


def test_by_category():
    """Test performance by query category."""
    print("\n\n📂 Test 4: Performance by Category")
    print("=" * 70)
    
    from collections import defaultdict
    rag = get_rag_pipeline()
    
    scores_by_category = defaultdict(list)
    
    for test in TEST_CASES:
        response = rag.query(test['query'])
        answer_lower = response.answer.lower()
        
        # Score by keyword presence
        keyword_matches = sum(
            1 for keyword in test['expected_keywords']
            if keyword.lower() in answer_lower
        )
        score = keyword_matches / len(test['expected_keywords'])
        
        scores_by_category[test['category']].append(score)
    
    print()
    for category, scores in sorted(scores_by_category.items()):
        avg = sum(scores) / len(scores)
        print(f"   {category:20s}: {avg*100:.1f}% ({len(scores)} queries)")
    
    return scores_by_category


def run_all_tests():
    """Run complete test suite."""
    print("🧪 SEC RAG System - Comprehensive Test Suite")
    print("=" * 70)
    print()
    
    start_time = time.time()
    
    # Run tests
    retrieval_score = test_retrieval_accuracy()
    answer_score = test_answer_quality()
    avg_retrieval_ms, avg_e2e_ms = test_performance()
    category_scores = test_by_category()
    
    total_time = time.time() - start_time
    
    # Final summary
    print("\n\n" + "=" * 70)
    print("📊 FINAL REPORT")
    print("=" * 70)
    print(f"\n✅ Retrieval Accuracy:  {retrieval_score*100:.1f}%")
    print(f"✅ Answer Quality:      {answer_score*100:.1f}%")
    print(f"✅ Retrieval Speed:     {avg_retrieval_ms:.0f}ms")
    print(f"✅ End-to-End Speed:    {avg_e2e_ms/1000:.1f}s")
    print(f"\n⏱️  Total test time: {total_time:.1f}s")
    
    # Overall grade
    overall = (retrieval_score + answer_score) / 2
    
    if overall >= 0.9:
        grade = "A+ 🌟🌟🌟"
    elif overall >= 0.8:
        grade = "A 🌟🌟"
    elif overall >= 0.7:
        grade = "B+ 🌟"
    else:
        grade = "B"
    
    print(f"\n🎯 Overall Grade: {grade}")
    print(f"   System Quality: {overall*100:.1f}%")
    
    print("\n" + "=" * 70)


if __name__ == "__main__":
    run_all_tests()