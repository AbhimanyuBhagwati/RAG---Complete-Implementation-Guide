# src/processing/text_splitter.py
"""
Simple iterative text splitter - no recursion, no langchain dependency.
"""
from typing import List
import tiktoken


class RecursiveTextSplitter:
    """
    Iteratively split text using different separators.
    No recursion - safe for very large documents.
    """
    
    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
        separators: List[str] = None
    ):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        
        if separators is None:
            self.separators = [
                "\n\n\n",  # Section breaks
                "\n\n",    # Paragraph breaks
                "\n",      # Line breaks
                ". ",      # Sentences
                ", ",      # Clauses
                " ",       # Words
                ""         # Characters
            ]
        else:
            self.separators = separators
            
        # Token counter
        self.tokenizer = tiktoken.get_encoding("cl100k_base")
    
    def _count_tokens(self, text: str) -> int:
        """Count tokens in text."""
        try:
            return len(self.tokenizer.encode(text))
        except:
            # Fallback to character-based estimate
            return len(text) // 4
    
    def split_text(self, text: str) -> List[str]:
        """
        Split text into chunks.
        
        Args:
            text: Text to split
            
        Returns:
            List of text chunks
        """
        if not text:
            return []
        
        # Start with the full text
        chunks_to_process = [text]
        final_chunks = []
        
        # Try each separator level
        for separator in self.separators:
            new_chunks_to_process = []
            
            for chunk in chunks_to_process:
                token_count = self._count_tokens(chunk)
                
                # If chunk is small enough, keep it
                if token_count <= self.chunk_size:
                    final_chunks.append(chunk)
                    continue
                
                # Split this chunk
                if separator == "":
                    # Character-level split as last resort
                    split_chunks = self._split_by_tokens(chunk)
                    new_chunks_to_process.extend(split_chunks)
                else:
                    # Split by separator
                    parts = chunk.split(separator)
                    
                    # Recombine parts with separator
                    current_chunk = []
                    current_size = 0
                    
                    for i, part in enumerate(parts):
                        part_size = self._count_tokens(part)
                        
                        # If single part is too large, need to split it further
                        if part_size > self.chunk_size:
                            # Save current chunk if exists
                            if current_chunk:
                                combined = separator.join(current_chunk)
                                new_chunks_to_process.append(combined)
                                current_chunk = []
                                current_size = 0
                            
                            # This part needs further splitting
                            new_chunks_to_process.append(part)
                            continue
                        
                        # Check if adding this part would exceed chunk size
                        potential_size = current_size + part_size
                        if i > 0:
                            potential_size += self._count_tokens(separator)
                        
                        if potential_size > self.chunk_size and current_chunk:
                            # Save current chunk
                            combined = separator.join(current_chunk)
                            final_chunks.append(combined)
                            
                            # Start new chunk with overlap
                            if len(current_chunk) > 1:
                                # Keep last part for overlap
                                overlap_part = current_chunk[-1]
                                overlap_size = self._count_tokens(overlap_part)
                                if overlap_size <= self.chunk_overlap:
                                    current_chunk = [overlap_part, part]
                                    current_size = overlap_size + part_size + self._count_tokens(separator)
                                else:
                                    current_chunk = [part]
                                    current_size = part_size
                            else:
                                current_chunk = [part]
                                current_size = part_size
                        else:
                            # Add to current chunk
                            current_chunk.append(part)
                            current_size = potential_size
                    
                    # Add final chunk
                    if current_chunk:
                        combined = separator.join(current_chunk)
                        if self._count_tokens(combined) <= self.chunk_size:
                            final_chunks.append(combined)
                        else:
                            new_chunks_to_process.append(combined)
            
            # Update chunks to process for next separator
            chunks_to_process = new_chunks_to_process
            
            # If nothing left to process, we're done
            if not chunks_to_process:
                break
        
        # Add any remaining chunks (even if too large)
        final_chunks.extend(chunks_to_process)
        
        # Remove empty chunks
        final_chunks = [c.strip() for c in final_chunks if c.strip()]
        
        return final_chunks
    
    def _split_by_tokens(self, text: str) -> List[str]:
        """
        Split text by token count when all else fails.
        """
        chunks = []
        tokens = self.tokenizer.encode(text)
        
        i = 0
        while i < len(tokens):
            # Take chunk_size tokens
            chunk_tokens = tokens[i:i + self.chunk_size]
            chunk_text = self.tokenizer.decode(chunk_tokens)
            chunks.append(chunk_text)
            
            # Move forward with overlap
            i += self.chunk_size - self.chunk_overlap
        
        return chunks