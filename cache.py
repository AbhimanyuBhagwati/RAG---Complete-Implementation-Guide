# src/retrieval/cache.py
from typing import Optional, Any
import hashlib
import json
from datetime import datetime, timedelta
import structlog

logger = structlog.get_logger()

class QueryCache:
    def __init__(self, ttl_minutes: int = 60, max_size: int = 1000):
        self.ttl = timedelta(minutes=ttl_minutes)
        self.max_size = max_size
        self.cache = {}
        self.hits = 0
        self.misses = 0
        logger.info("cache_initialized", ttl_minutes=ttl_minutes, max_size=max_size)
    
    def _make_key(self, query: str, **kwargs) -> str:
        key_data = {'query': query.lower().strip(), **kwargs}
        key_str = json.dumps(key_data, sort_keys=True)
        return hashlib.md5(key_str.encode()).hexdigest()
    
    def get(self, query: str, **kwargs) -> Optional[Any]:
        key = self._make_key(query, **kwargs)
        if key in self.cache:
            value, timestamp = self.cache[key]
            if datetime.now() - timestamp < self.ttl:
                self.hits += 1
                return value
            del self.cache[key]
        self.misses += 1
        return None
    
    def set(self, query: str, value: Any, **kwargs) -> None:
        if len(self.cache) >= self.max_size:
            oldest_key = min(self.cache.keys(), key=lambda k: self.cache[k][1])
            del self.cache[oldest_key]
        key = self._make_key(query, **kwargs)
        self.cache[key] = (value, datetime.now())
    
    @property
    def hit_rate(self) -> float:
        total = self.hits + self.misses
        return self.hits / total if total > 0 else 0.0
    
    @property
    def stats(self) -> dict:
        return {
            'size': len(self.cache),
            'hits': self.hits,
            'misses': self.misses,
            'hit_rate': self.hit_rate,
            'max_size': self.max_size,
        }

_cache = None
def get_cache() -> QueryCache:
    global _cache
    if _cache is None:
        _cache = QueryCache()
    return _cache
