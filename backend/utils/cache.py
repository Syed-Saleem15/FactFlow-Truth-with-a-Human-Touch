# backend/utils/cache.py
from typing import Optional, Any
import json
from datetime import datetime, timedelta

class Cache:
    """Simple in-memory cache (no Redis needed for demo)"""
    
    def __init__(self):
        self._cache = {}
        self._timestamps = {}
        self._ttl = 3600  # 1 hour TTL
    
    def get(self, key: str) -> Optional[Any]:
        """Get cached value if exists and not expired"""
        if key in self._cache:
            # Check if expired
            if key in self._timestamps:
                age = (datetime.now() - self._timestamps[key]).total_seconds()
                if age > self._ttl:
                    # Expired, remove it
                    del self._cache[key]
                    del self._timestamps[key]
                    return None
            
            return self._cache[key]
        return None
    
    def set(self, key: str, value: Any) -> None:
        """Set cache value with timestamp"""
        self._cache[key] = value
        self._timestamps[key] = datetime.now()
    
    def clear(self) -> None:
        """Clear all cache"""
        self._cache.clear()
        self._timestamps.clear()
    
    def delete(self, key: str) -> None:
        """Delete specific cache entry"""
        if key in self._cache:
            del self._cache[key]
        if key in self._timestamps:
            del self._timestamps[key]