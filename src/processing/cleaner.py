import re
import unicodedata
from typing import List


class SECTextCleaner:
    """Clean SEC filing text for better RAG performance."""
    
    def __init__(self):
        # Patterns to remove
        self.removal_patterns = [
            r"Table of Contents",
            r"^\s*\d+\s*$",  # Page numbers
            r"EDGAR Online",
            r"www\.sec\.gov",
            r"Click here for.*",
            r"See accompanying notes.*",
        ]
        
        self.removal_regex = [
            re.compile(p, re.IGNORECASE | re.MULTILINE) 
            for p in self.removal_patterns
        ]
    
    def clean(self, text: str) -> str:
        """Apply all cleaning operations."""
        if not text:
            return ""
        
        # Unicode normalization
        text = unicodedata.normalize("NFKC", text)
        
        # Fix common character issues
        text = self._fix_characters(text)
        
        # Remove noise patterns
        text = self._remove_noise(text)
        
        # Normalize whitespace
        text = self._normalize_whitespace(text)
        
        return text.strip()
    
    def _fix_characters(self, text: str) -> str:
        """Fix common character encoding issues."""
        replacements = {
            "\u2018": "'",   # Left single quote
            "\u2019": "'",   # Right single quote
            "\u201c": '"',   # Left double quote
            "\u201d": '"',   # Right double quote
            "\u2013": "-",   # En dash
            "\u2014": "-",   # Em dash
            "\u2026": "...", # Ellipsis
            "\u00a0": " ",   # Non-breaking space
            "\u00ad": "",    # Soft hyphen
            "\ufeff": "",    # BOM
            "\x00": "",      # Null byte
        }
        
        for old, new in replacements.items():
            text = text.replace(old, new)
        
        return text
    
    def _remove_noise(self, text: str) -> str:
        """Remove common noise patterns."""
        for pattern in self.removal_regex:
            text = pattern.sub("", text)
        return text
    
    def _normalize_whitespace(self, text: str) -> str:
        """Normalize whitespace while preserving structure."""
        # Replace multiple spaces with single space
        text = re.sub(r" +", " ", text)
        
        # Normalize line breaks
        text = re.sub(r"\r\n", "\n", text)
        text = re.sub(r"\r", "\n", text)
        
        # Remove excessive blank lines (more than 2)
        text = re.sub(r"\n{3,}", "\n\n", text)
        
        # Strip lines
        lines = [line.strip() for line in text.split("\n")]
        text = "\n".join(lines)
        
        return text
    
    def clean_for_embedding(self, text: str, max_length: int = 8000) -> str:
        """Clean and truncate text for embedding."""
        text = self.clean(text)
        
        if len(text) > max_length:
            # Truncate at sentence boundary if possible
            truncated = text[:max_length]
            last_period = truncated.rfind(".")
            if last_period > max_length * 0.8:
                truncated = truncated[:last_period + 1]
            text = truncated + "..."
        
        return text


def clean_text(text: str) -> str:
    """Convenience function to clean text."""
    cleaner = SECTextCleaner()
    return cleaner.clean(text)
