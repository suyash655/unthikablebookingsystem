"""
Mock Redis implementation for development without requiring Redis server
"""
import asyncio
import time
from typing import Dict, Optional, Any


class MockRedis:
    def __init__(self):
        self._data: Dict[str, Any] = {}
        self._expires: Dict[str, float] = {}
    
    def _is_expired(self, key: str) -> bool:
        if key in self._expires:
            return time.time() > self._expires[key]
        return False
    
    def _cleanup_expired(self, key: str):
        if self._is_expired(key):
            self._data.pop(key, None)
            self._expires.pop(key, None)
            
    async def set(self, key: str, value: str, nx: bool = False, px: Optional[int] = None) -> bool:
        self._cleanup_expired(key)
        
        if nx and key in self._data:
            return False
            
        self._data[key] = value
        
        if px:
            self._expires[key] = time.time() + (px / 1000)
            
        return True
    
    async def get(self, key: str) -> Optional[str]:
        self._cleanup_expired(key)
        return self._data.get(key)
    
    async def delete(self, *keys: str) -> int:
        count = 0
        for key in keys:
            if key in self._data:
                del self._data[key]
                self._expires.pop(key, None)
                count += 1
        return count
    
    async def ping(self) -> bool:
        return True
    
    async def publish(self, channel: str, message: str):
        # Mock publish - in real app this would broadcast to subscribers
        pass
    
    async def aclose(self):
        pass


# Global mock instance
mock_redis_instance = MockRedis()


async def get_mock_redis():
    """Mock Redis dependency for development"""
    yield mock_redis_instance