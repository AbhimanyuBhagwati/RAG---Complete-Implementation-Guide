#!/usr/bin/env python3
"""
Create embeddings for all chunks and store in ChromaDB.
MEMORY OPTIMIZED VERSION for M3 Max - FIXED
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import json
import gc
import torch
from tqdm import tqdm
import structlog

from src.config.settings import get_settings
from src.embeddings.local_embeddings import LocalEmbeddings
from src.vector_store.chroma_store import ChromaVectorStore

logger = structlog.get_logger()


def create_all_embeddings():
    """Create embeddings for all chunks and store in ChromaDB."""
    settings = get_settings()
    
    # Load chunks
    chunks_file = settings.CHUNKS_DIR / "all_chunks.json"
    if not chunks_file.exists():
        print(f"❌ Chunks file not found: {chunks_file}")
        print("   Run process_filings.py first!")
        return
    
    print("📂 Loading chunks...")
    with open(chunks_file, 'r') as f:
        chunks = json.load(f)
    
    print(f"📦 Loaded {len(chunks)} chunks")
    
    # Initialize embedder
    print("\n🤖 Loading embedding model...")
    embedder = LocalEmbeddings()
    print(f"   Model: {embedder.model_name}")
    print(f"   Device: {embedder.device}")
    print(f"   Dimension: {embedder.dimension}")
    
    # Initialize vector store
    print("\n💾 Initializing vector store...")
    vector_store = ChromaVectorStore()
    
    # Check if already populated
    existing_count = vector_store.count()
    if existing_count > 0:
        print(f"   ⚠️  Vector store already has {existing_count} documents")
        response = input("   Delete and recreate? (y/n): ")
        if response.lower() == 'y':
            vector_store.delete_all()
        else:
            print("   Skipping embedding creation.")
            return
    
    # Extract data
    texts = [chunk["text"] for chunk in chunks]
    ids = [chunk["id"] for chunk in chunks]
    metadatas = [chunk["metadata"] for chunk in chunks]
    
    # MEMORY OPTIMIZATION: Process and save in batches
    print("\n⚡ Creating embeddings (MEMORY OPTIMIZED)...")
    print("   Using small batches to avoid OOM errors...")
    
    EMBED_BATCH_SIZE = 8  # Small batches for embedding to avoid OOM
    SAVE_BATCH_SIZE = 100  # Accumulate this many before saving to ChromaDB
    
    accumulated_ids = []
    accumulated_texts = []
    accumulated_embeddings = []
    accumulated_metadatas = []
    
    total_saved = 0
    
    # Process in small batches
    for i in tqdm(range(0, len(texts), EMBED_BATCH_SIZE), desc="Creating embeddings"):
        batch_end = min(i + EMBED_BATCH_SIZE, len(texts))
        batch_texts = texts[i:batch_end]
        
        # Create embeddings for this small batch
        batch_embeddings = embedder.embed_batch(
            batch_texts,
            batch_size=EMBED_BATCH_SIZE,
            show_progress=False
        )
        
        # Accumulate
        accumulated_ids.extend(ids[i:batch_end])
        accumulated_texts.extend(texts[i:batch_end])
        accumulated_embeddings.extend(batch_embeddings)
        accumulated_metadatas.extend(metadatas[i:batch_end])
        
        # Save when we have enough accumulated OR we're done
        should_save = (
            len(accumulated_ids) >= SAVE_BATCH_SIZE or 
            batch_end >= len(texts)
        )
        
        if should_save and len(accumulated_ids) > 0:
            # Save to ChromaDB
            vector_store.add_documents(
                ids=accumulated_ids,
                texts=accumulated_texts,
                embeddings=accumulated_embeddings,
                metadatas=accumulated_metadatas
            )
            
            total_saved += len(accumulated_ids)
            
            # Clear accumulated data
            accumulated_ids = []
            accumulated_texts = []
            accumulated_embeddings = []
            accumulated_metadatas = []
            
            # Force garbage collection
            gc.collect()
            if torch.backends.mps.is_available():
                torch.mps.empty_cache()
    
    # Verify
    final_count = vector_store.count()
    
    print("\n" + "="*50)
    print("✅ Embedding Complete!")
    print("="*50)
    print(f"📦 Chunks embedded: {len(chunks)}")
    print(f"💾 Documents in ChromaDB: {final_count}")
    print(f"📁 Stored in: {settings.CHROMA_DIR}")
    
    if final_count != len(chunks):
        print(f"\n⚠️  WARNING: Mismatch in counts!")
        print(f"   Expected: {len(chunks)}")
        print(f"   Got: {final_count}")


if __name__ == "__main__":
    create_all_embeddings()