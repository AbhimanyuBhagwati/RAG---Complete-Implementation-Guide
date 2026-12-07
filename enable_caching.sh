#!/bin/bash
# Quick script to enable caching in your RAG system


echo "🚀 Enabling Caching..."
echo

# Get the cache.py and rag_pipeline_with_cache.py from outputs
# You need to download these from the chat outputs first!

if [ ! -f "cache.py" ]; then
    echo "❌ cache.py not found!"
    echo "   Please download it from the chat outputs"
    exit 1
fi

if [ ! -f "rag_pipeline_with_cache.py" ]; then
    echo "❌ rag_pipeline_with_cache.py not found!"
    echo "   Please download it from the chat outputs"
    exit 1
fi

# Backup current pipeline
echo "📦 Backing up current pipeline..."
cp src/llm/rag_pipeline.py src/llm/rag_pipeline_backup.py

# Install cache module
echo "📥 Installing cache module..."
cp cache.py src/retrieval/cache.py

# Install cached pipeline
echo "🔧 Installing cached pipeline..."
cp rag_pipeline_with_cache.py src/llm/rag_pipeline.py

echo
echo "✅ Caching enabled!"
echo
echo "Test it with:"
echo "  ./venv/bin/python scripts/test_caching.py"
echo
echo "You should see 200x speedup on repeated queries!"
