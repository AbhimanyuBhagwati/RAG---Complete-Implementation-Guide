#!/usr/bin/env python3
"""
Test the complete RAG pipeline.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.llm.rag_pipeline import RAGPipeline


def test_rag():
    """Test RAG with sample questions."""
    print("🤖 Initializing RAG Pipeline...")
    print("   (Loading embeddings, vector store, and checking Ollama...)\n")
    
    rag = RAGPipeline()
    
    # Check Ollama
    if not rag.llm.is_available():
        print("\n❌ Ollama is not running!")
        print("\nTo fix this:")
        print("  1. In a separate terminal, run: ollama serve")
        print("  2. Then run this script again")
        print("\nIf you don't have Ollama installed:")
        print("  brew install ollama")
        print("  ollama serve")
        print("  ollama pull qwen2.5:7b-instruct")
        return
    
    print("✅ All components ready!\n")
    
    # Test questions
    test_questions = [
        "What is Apple's total revenue for 2023?",
        "What are Tesla's main risk factors?",
        "Compare Microsoft and Google's revenue",
    ]
    
    print("=" * 70)
    print("Testing RAG Pipeline with AI-Generated Answers")
    print("=" * 70)
    
    for question in test_questions:
        print(f"\n📝 Question: {question}")
        print("-" * 70)
        
        response = rag.query(question)
        
        print(f"\n💬 Answer:\n{response.answer}")
        
        print(f"\n📊 Stats:")
        print(f"   Sources: {len(response.sources)}")
        print(f"   Retrieval: {response.retrieval_time_ms:.0f}ms")
        print(f"   Generation: {response.generation_time_ms:.0f}ms")
        print(f"   Total: {response.total_time_ms:.0f}ms")
        print(f"   Tokens: {response.prompt_tokens} + {response.completion_tokens} = {response.prompt_tokens + response.completion_tokens}")
        
        print(f"\n📚 Sources:")
        for i, src in enumerate(response.sources[:3], 1):
            print(f"   [{i}] {src.ticker} {src.year}: {src.section}")
        
        print()
    
    print("=" * 70)
    print("✅ RAG Test Complete!")
    print("=" * 70)
    print("\n🎉 Your RAG system is fully working!")
    print("\nNext steps:")
    print("  - Try your own questions!")
    print("  - Build the FastAPI backend (Phase 5)")
    print("  - Create a React frontend (Phase 6)")


if __name__ == "__main__":
    test_rag()