from typing import Dict, Any
from fastapi import APIRouter, Depends, status, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.services.user_service import UserService
from app.schemas.user_schema import (
    UserPublic,
    UserUpdate,
    UserList,
    PasswordChange,
)
from app.api.v1.deps import (
    get_current_active_user,
    get_current_superuser,
    get_user_service,
    rate_limit_api,
    CacheControl,
)
from app.utils.redis_client import redis_client
from app.core.config import settings
from app.core.logging import logger


router = APIRouter(prefix="/users", tags=["users"])


@router.get(
    "/",
    response_model=UserList,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(rate_limit_api)],
    summary="List users",
    description="Get paginated list of users (admin only)."
)
async def list_users(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Page size"),
    active_only: bool = Query(True, description="Show only active users"),
    cache_control: Dict[str, str] = Depends(CacheControl(max_age=60)),
    current_user: UserPublic = Depends(get_current_superuser),
    user_service: UserService = Depends(get_user_service),
) -> UserList:
    """
    List users endpoint (admin only).
    
    Returns paginated list of users with Redis caching.
    """
    # Create cache key
    cache_key = f"users:list:page:{page}:size:{size}:active:{active_only}"
    
    # Try to get from cache
    cached_data = await redis_client.get(cache_key)
    if cached_data:
        logger.info(f"Cache hit for {cache_key}")
        return UserList(**cached_data)
    
    # Get from database
    logger.info(f"Cache miss for {cache_key}, querying database")
    user_list = await user_service.list_users(
        page=page,
        size=size,
        active_only=active_only
    )
    
    # Store in cache
    await redis_client.set(
        cache_key,
        user_list.model_dump(),
        expire=settings.REDIS_CACHE_TTL
    )
    
    return user_list


@router.get(
    "/{user_id}",
    response_model=UserPublic,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(rate_limit_api)],
    summary="Get user by ID",
    description="Get user profile by ID (admin or self)."
)
async def get_user(
    user_id: int,
    current_user: UserPublic = Depends(get_current_active_user),
    user_service: UserService = Depends(get_user_service),
) -> UserPublic:
    """
    Get user by ID endpoint.
    
    Users can view their own profile, admins can view any profile.
    """
    # Check permissions
    if current_user.id != user_id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Create cache key
    cache_key = f"user:{user_id}"
    
    # Try to get from cache
    cached_data = await redis_client.get(cache_key)
    if cached_data:
        logger.info(f"Cache hit for {cache_key}")
        return UserPublic(**cached_data)
    
    # Get from database
    logger.info(f"Cache miss for {cache_key}, querying database")
    user = await user_service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Store in cache
    await redis_client.set(
        cache_key,
        user.model_dump(),
        expire=settings.REDIS_CACHE_TTL
    )
    
    return user


@router.put(
    "/{user_id}",
    response_model=UserPublic,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(rate_limit_api)],
    summary="Update user",
    description="Update user profile (admin or self)."
)
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    current_user: UserPublic = Depends(get_current_active_user),
    user_service: UserService = Depends(get_user_service),
) -> UserPublic:
    """
    Update user endpoint.
    
    Users can update their own profile, admins can update any profile.
    """
    # Check permissions
    if current_user.id != user_id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Update user
    updated_user = await user_service.update_user(user_id, user_data)
    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Invalidate cache
    cache_key = f"user:{user_id}"
    await redis_client.delete(cache_key)
    
    # Also invalidate user list cache (simplified - in production use more granular invalidation)
    await redis_client.flush_cache_pattern("users:list:*")
    
    logger.info(f"User updated: {updated_user.email} (ID: {updated_user.id})")
    return updated_user


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(rate_limit_api)],
    summary="Delete user",
    description="Delete user account (admin or self)."
)
async def delete_user(
    user_id: int,
    current_user: UserPublic = Depends(get_current_active_user),
    user_service: UserService = Depends(get_user_service),
) -> Dict[str, Any]:
    """
    Delete user endpoint.
    
    Users can delete their own account, admins can delete any account.
    """
    # Check permissions
    if current_user.id != user_id and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Prevent self-deletion for superusers (optional safety check)
    if current_user.id == user_id and current_user.is_superuser:
        # Check if there are other superusers
        # This is a simplified check - in production, implement proper validation
        logger.warning(f"Superuser {current_user.email} attempting self-deletion")
    
    # Delete user
    success = await user_service.delete_user(user_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Invalidate cache
    cache_key = f"user:{user_id}"
    await redis_client.delete(cache_key)
    await redis_client.flush_cache_pattern("users:list:*")
    
    logger.info(f"User deleted: ID {user_id}")
    return {
        "success": True,
        "message": "User deleted successfully",
        "user_id": user_id,
    }


@router.post(
    "/{user_id}/change-password",
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(rate_limit_api)],
    summary="Change password",
    description="Change user password (self only)."
)
async def change_password(
    user_id: int,
    password_data: PasswordChange,
    current_user: UserPublic = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> Dict[str, Any]:
    """
    Change password endpoint.
    
    Users can only change their own password.
    """
    # Check permissions
    if current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Can only change your own password"
        )
    
    # TODO: Implement password change logic
    # This would involve:
    # 1. Verifying current password
    # 2. Hashing new password
    # 3. Updating in database
    # 4. Invalidating user sessions/tokens
    
    logger.info(f"Password change requested for user: {current_user.email}")
    
    return {
        "success": True,
        "message": "Password change endpoint - implementation pending",
        "user_id": user_id,
    }


@router.get(
    "/me/profile",
    response_model=UserPublic,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(rate_limit_api)],
    summary="Get my profile",
    description="Get current user's profile (convenience endpoint)."
)
async def get_my_profile(
    current_user: UserPublic = Depends(get_current_active_user),
) -> UserPublic:
    """
    Get current user's profile.
    
    Convenience endpoint that returns the same as /auth/me.
    """
    return current_user


@router.get(
    "/health",
    status_code=status.HTTP_200_OK,
    summary="Users health check",
    description="Check users service health."
)
async def users_health() -> Dict[str, Any]:
    """
    Users service health check endpoint.
    """
    return {
        "status": "healthy",
        "service": "users",
        "timestamp": datetime.utcnow().isoformat(),
    }


# Import datetime after router definition
from datetime import datetime