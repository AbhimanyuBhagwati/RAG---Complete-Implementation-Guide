import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.llm.rag_pipeline import RAGPipeline


def test_rag():
    """Test RAG with sample questions."""
    
    print("🤖 Initializing RAG Pipeline...")
    print("   (This loads embedding model, reranker, and checks Ollama)")
    
    rag = RAGPipeline()
    
    # Check Ollama
    if not rag.llm.is_available():
        print("\n❌ Ollama is not running!")
        print("   Start it with: ollama serve")
        return
    
    print("✅ All components ready!")
    
    # Test questions
    test_questions = [
        "What is Apple's total revenue for 2023?",
        "What are Tesla's main risk factors?",
        "Compare Microsoft and Google's cloud revenue",
    ]
    
    print("\n" + "="*60)
    print("Testing RAG Pipeline")
    print("="*60)
    
    for question in test_questions:
        print(f"\n📝 Question: {question}")
        print("-" * 50)
        
        response = rag.query(question)
        
        print(f"\n💬 Answer:\n{response.answer}")
        
        print(f"\n📊 Stats:")
        print(f"   Sources: {len(response.sources)}")
        print(f"   Retrieval: {response.retrieval_time_ms:.0f}ms")
        print(f"   Generation: {response.generation_time_ms:.0f}ms")
        print(f"   Total: {response.total_time_ms:.0f}ms")
        
        print(f"\n📚 Sources used:")
        for src in response.sources[:3]:
            print(f"   - {src.ticker} {src.year}: {src.section}")
    
    print("\n" + "="*60)
    print("✅ RAG Test Complete!")
    print("="*60)


if __name__ == "__main__":
    test_rag()
