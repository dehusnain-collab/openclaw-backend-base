import json
from typing import Optional, Any, Union
from redis.asyncio import Redis, ConnectionPool
from redis.exceptions import RedisError

from app.core.config import settings
from app.core.logging import logger


class RedisClient:
    """Async Redis client wrapper with connection pooling."""
    
    def __init__(self):
        self.pool: Optional[ConnectionPool] = None
        self.client: Optional[Redis] = None
        self._initialize()
    
    def _initialize(self):
        """Initialize Redis connection pool."""
        try:
            self.pool = ConnectionPool.from_url(
                settings.REDIS_URL.unicode_string(),
                max_connections=20,
                decode_responses=True,
            )
            logger.info("Redis connection pool initialized")
        except Exception as e:
            logger.error(f"Failed to initialize Redis pool: {str(e)}")
            raise
    
    async def get_client(self) -> Redis:
        """Get Redis client instance."""
        if not self.client:
            self.client = Redis(connection_pool=self.pool)
        return self.client
    
    async def close(self):
        """Close Redis connections."""
        if self.client:
            await self.client.close()
        if self.pool:
            await self.pool.disconnect()
        logger.info("Redis connections closed")
    
    async def set(
        self,
        key: str,
        value: Union[str, dict, list],
        expire: Optional[int] = None
    ) -> bool:
        """Set a key-value pair with optional expiration."""
        try:
            client = await self.get_client()
            
            # Serialize non-string values
            if not isinstance(value, str):
                value = json.dumps(value)
            
            if expire:
                await client.setex(key, expire, value)
            else:
                await client.set(key, value)
            
            return True
        except RedisError as e:
            logger.error(f"Redis set error for key {key}: {str(e)}")
            return False
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value by key."""
        try:
            client = await self.get_client()
            value = await client.get(key)
            
            if value is None:
                return None
            
            # Try to deserialize JSON
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        except RedisError as e:
            logger.error(f"Redis get error for key {key}: {str(e)}")
            return None
    
    async def delete(self, key: str) -> bool:
        """Delete a key."""
        try:
            client = await self.get_client()
            result = await client.delete(key)
            return result > 0
        except RedisError as e:
            logger.error(f"Redis delete error for key {key}: {str(e)}")
            return False
    
    async def exists(self, key: str) -> bool:
        """Check if key exists."""
        try:
            client = await self.get_client()
            return await client.exists(key) > 0
        except RedisError as e:
            logger.error(f"Redis exists error for key {key}: {str(e)}")
            return False
    
    async def expire(self, key: str, seconds: int) -> bool:
        """Set expiration time for a key."""
        try:
            client = await self.get_client()
            return await client.expire(key, seconds)
        except RedisError as e:
            logger.error(f"Redis expire error for key {key}: {str(e)}")
            return False
    
    async def incr(self, key: str, amount: int = 1) -> Optional[int]:
        """Increment a counter."""
        try:
            client = await self.get_client()
            return await client.incrby(key, amount)
        except RedisError as e:
            logger.error(f"Redis incr error for key {key}: {str(e)}")
            return None
    
    async def hset(self, key: str, field: str, value: Any) -> bool:
        """Set hash field value."""
        try:
            client = await self.get_client()
            
            # Serialize non-string values
            if not isinstance(value, str):
                value = json.dumps(value)
            
            return await client.hset(key, field, value) > 0
        except RedisError as e:
            logger.error(f"Redis hset error for key {key}, field {field}: {str(e)}")
            return False
    
    async def hget(self, key: str, field: str) -> Optional[Any]:
        """Get hash field value."""
        try:
            client = await self.get_client()
            value = await client.hget(key, field)
            
            if value is None:
                return None
            
            # Try to deserialize JSON
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        except RedisError as e:
            logger.error(f"Redis hget error for key {key}, field {field}: {str(e)}")
            return None
    
    async def hgetall(self, key: str) -> Optional[dict]:
        """Get all hash fields and values."""
        try:
            client = await self.get_client()
            data = await client.hgetall(key)
            
            if not data:
                return None
            
            # Try to deserialize JSON values
            result = {}
            for field, value in data.items():
                try:
                    result[field] = json.loads(value)
                except json.JSONDecodeError:
                    result[field] = value
            
            return result
        except RedisError as e:
            logger.error(f"Redis hgetall error for key {key}: {str(e)}")
            return None
    
    async def flush_cache_pattern(self, pattern: str) -> int:
        """Delete all keys matching a pattern."""
        try:
            client = await self.get_client()
            keys = await client.keys(pattern)
            
            if not keys:
                return 0
            
            deleted = await client.delete(*keys)
            logger.info(f"Flushed {deleted} keys matching pattern: {pattern}")
            return deleted
        except RedisError as e:
            logger.error(f"Redis flush pattern error for {pattern}: {str(e)}")
            return 0


# Global Redis client instance
redis_client = RedisClient()