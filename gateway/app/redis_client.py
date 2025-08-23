import redis.asyncio as redis
import json
import logging
import ssl
from typing import Optional, Any
from app.config import settings

logger = logging.getLogger(__name__)

class RedisClient:
    def __init__(self):
        self.redis: Optional[redis.Redis] = None
    
    async def init_redis(self):
        try:
            # Parse the Redis URL to get host and port
            from urllib.parse import urlparse
            parsed = urlparse(settings.redis_url)
            host = parsed.hostname
            port = parsed.port or 6379
            
            # Create SSL context for AWS ElastiCache
            ssl_context = ssl.create_default_context()
            ssl_context.check_hostname = False
            ssl_context.verify_mode = ssl.CERT_NONE
            
            self.redis = redis.Redis(
                host=host,
                port=port,
                encoding="utf-8",
                decode_responses=True,
                ssl=True,
                ssl_context=ssl_context
            )
            # Test connection
            await self.redis.ping()
            logger.info("Redis connection initialized successfully")
        except Exception as error:
            logger.error(f"Failed to initialize Redis connection: {error}")
            raise
    
    async def close_redis(self):
        if self.redis:
            await self.redis.close()
            logger.info("Redis connection closed")
    
    async def get(self, key: str) -> Optional[Any]:
        try:
            value = await self.redis.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as error:
            logger.error(f"Redis GET error for key {key}: {error}")
            return None
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        try:
            serialized_value = json.dumps(value, default=str)
            if ttl is None:
                ttl = settings.redis_cache_ttl
            
            await self.redis.setex(key, ttl, serialized_value)
            logger.info(f"Cached data for key: {key}")
            return True
        except Exception as error:
            logger.error(f"Redis SET error for key {key}: {error}")
            return False
    
    async def delete(self, key: str) -> bool:
        try:
            result = await self.redis.delete(key)
            return bool(result)
        except Exception as error:
            logger.error(f"Redis DELETE error for key {key}: {error}")
            return False

redis_client = RedisClient()

async def init_redis():
    await redis_client.init_redis()

async def get_redis():
    return redis_client