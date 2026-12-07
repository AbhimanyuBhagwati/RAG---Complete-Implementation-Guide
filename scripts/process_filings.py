import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import json
from tqdm import tqdm
import structlog

from src.config.settings import get_settings
from src.processing.html_extractor import SECHTMLExtractor
from src.processing.cleaner import SECTextCleaner
from src.processing.chunker import SECChunker

logger = structlog.get_logger()


def process_all_filings():
    """Process all SEC filings in the data directory."""
    settings = get_settings()
    
    # Initialize components
    extractor = SECHTMLExtractor()
    cleaner = SECTextCleaner()
    chunker = SECChunker()
    
    # Get all HTML files
    html_files = list(settings.SEC_FILINGS_DIR.glob("*.html"))
    
    if not html_files:
        print(f"❌ No HTML files found in {settings.SEC_FILINGS_DIR}")
        print("   Run the download script first!")
        return
    
    print(f"📄 Found {len(html_files)} filings to process")
    
    all_chunks = []
    processing_stats = []
    
    for filepath in tqdm(html_files, desc="Processing filings"):
        try:
            # Extract
            filing = extractor.extract(filepath)
            
            # Clean section content
            for section in filing.sections:
                section.content = cleaner.clean(section.content)
            
            # Chunk
            chunks = chunker.chunk_filing(filing)
            all_chunks.extend(chunks)
            
            processing_stats.append({
                "ticker": filing.ticker,
                "year": filing.year,
                "company_name": filing.company_name,
                "sections": len(filing.sections),
                "chunks": len(chunks),
                "total_chars": filing.total_chars,
            })
            
        except Exception as e:
            logger.error("processing_failed", filepath=str(filepath), error=str(e))
            continue
    
    # Save chunks
    chunks_file = settings.CHUNKS_DIR / "all_chunks.json"
    with open(chunks_file, 'w') as f:
        json.dump(
            [chunk.to_dict() for chunk in all_chunks],
            f,
            indent=2
        )
    
    # Save stats
    stats_file = settings.CHUNKS_DIR / "processing_stats.json"
    with open(stats_file, 'w') as f:
        json.dump(processing_stats, f, indent=2)
    
    # Print summary
    print("\n" + "="*50)
    print("✅ Processing Complete!")
    print("="*50)
    print(f"📁 Filings processed: {len(processing_stats)}")
    print(f"📦 Total chunks created: {len(all_chunks)}")
    print(f"💾 Chunks saved to: {chunks_file}")
    
    # Show per-company stats
    print("\n📊 Per-Company Statistics:")
    for stat in sorted(processing_stats, key=lambda x: x["ticker"]):
        print(f"   {stat['ticker']} ({stat['year']}): {stat['chunks']} chunks")


if __name__ == "__main__":
    process_all_filings()
