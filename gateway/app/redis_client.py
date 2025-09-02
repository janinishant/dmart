import redis.asyncio as redis
import json
import logging
import ssl
from typing import Optional, Any
from app.config import settings
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

class RedisClient:
    def __init__(self):
        self.redis: Optional[redis.Redis] = None
        self.connected: bool = False
    
    async def ensure_connected(self):
        """Lazily initialize Redis connection on first use"""
        if self.connected and self.redis:
            return True
        
        try:
            # Parse the Redis URL to get host and port
            parsed = urlparse(settings.redis_url)
            host = parsed.hostname
            port = parsed.port or 6379
            
            self.redis = redis.Redis(
                host=host,
                port=port,
                encoding="utf-8",
                decode_responses=True,
                ssl=True,
                ssl_cert_reqs=None,
                ssl_check_hostname=False
            )
            # Test connection
            await self.redis.ping()
            self.connected = True
            logger.info("Redis connection initialized successfully")
            return True
        except Exception as error:
            logger.error(f"Failed to initialize Redis connection: {error}")
            self.connected = False
            self.redis = None
            return False
    
    async def close_redis(self):
        if self.redis:
            await self.redis.close()
            self.connected = False
            logger.info("Redis connection closed")
    
    async def get(self, key: str) -> Optional[Any]:
        if not await self.ensure_connected():
            return None
        
        try:
            value = await self.redis.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as error:
            logger.error(f"Redis GET error for key {key}: {error}")
            self.connected = False
            return None
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        if not await self.ensure_connected():
            return False
        
        try:
            serialized_value = json.dumps(value, default=str)
            if ttl is None:
                ttl = settings.redis_cache_ttl
            
            await self.redis.setex(key, ttl, serialized_value)
            logger.info(f"Cached data for key: {key}")
            return True
        except Exception as error:
            logger.error(f"Redis SET error for key {key}: {error}")
            self.connected = False
            return False
    
    async def delete(self, key: str) -> bool:
        if not await self.ensure_connected():
            return False
        
        try:
            result = await self.redis.delete(key)
            return bool(result)
        except Exception as error:
            logger.error(f"Redis DELETE error for key {key}: {error}")
            self.connected = False
            return False

redis_client = RedisClient()

async def get_redis():
    return redis_client