from typing import AsyncGenerator, Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.services.auth_service import AuthService
from app.schemas.user_schema import UserPublic
from app.core.logging import logger
from app.utils.redis_client import redis_client


# HTTP Bearer scheme for token authentication
security = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> UserPublic:
    """
    Dependency to get current authenticated user.
    
    Validates JWT token and returns the user object.
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    try:
        auth_service = AuthService(db)
        user = await auth_service.get_current_user(credentials.credentials)
        return user
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in get_current_user: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_active_user(
    current_user: UserPublic = Depends(get_current_user),
) -> UserPublic:
    """
    Dependency to get current active user.
    
    Checks if the user account is active.
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    return current_user


async def get_current_superuser(
    current_user: UserPublic = Depends(get_current_user),
) -> UserPublic:
    """
    Dependency to get current superuser.
    
    Checks if the user has superuser privileges.
    """
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    return current_user


async def get_redis_cache() -> AsyncGenerator:
    """
    Dependency to get Redis cache client.
    
    Yields the Redis client instance for caching operations.
    """
    try:
        client = await redis_client.get_client()
        yield client
    except Exception as e:
        logger.error(f"Redis cache dependency error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Cache service unavailable"
        )


async def get_auth_service(
    db: AsyncSession = Depends(get_db),
) -> AuthService:
    """
    Dependency to get AuthService instance.
    """
    return AuthService(db)


async def get_user_service(
    db: AsyncSession = Depends(get_db),
) -> UserService:
    """
    Dependency to get UserService instance.
    """
    return UserService(db)


# Rate limiting dependencies
class RateLimiter:
    """
    Rate limiter dependency using Redis.
    
    Limits requests based on client IP and endpoint.
    """
    
    def __init__(
        self,
        requests_per_minute: int = 60,
        key_prefix: str = "rate_limit"
    ):
        self.requests_per_minute = requests_per_minute
        self.key_prefix = key_prefix
    
    async def __call__(
        self,
        request,
        redis = Depends(get_redis_cache),
    ):
        # Get client IP
        client_ip = request.client.host if request.client else "unknown"
        
        # Create rate limit key
        minute = int(time.time() // 60)
        key = f"{self.key_prefix}:{client_ip}:{request.url.path}:{minute}"
        
        # Get current count
        current = await redis.get(key) or 0
        
        # Check if limit exceeded
        if int(current) >= self.requests_per_minute:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded",
                headers={"Retry-After": "60"},
            )
        
        # Increment counter
        await redis.incr(key)
        await redis.expire(key, 60)  # Expire after 1 minute
        
        return True


# Common rate limiters
rate_limit_default = RateLimiter(requests_per_minute=60)
rate_limit_auth = RateLimiter(requests_per_minute=10, key_prefix="rate_limit_auth")
rate_limit_api = RateLimiter(requests_per_minute=100, key_prefix="rate_limit_api")


# Cache control dependencies
class CacheControl:
    """
    Cache control dependency for setting cache headers.
    """
    
    def __init__(self, max_age: int = 300):
        self.max_age = max_age
    
    async def __call__(self):
        return {"Cache-Control": f"public, max-age={self.max_age}"}


# Import time and UserService after class definitions
import time
from app.services.user_service import UserService