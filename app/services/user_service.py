from typing import Optional, List, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.repository.user_repository import UserRepository
from app.schemas.user_schema import UserCreate, UserUpdate, UserPublic, UserList
from app.core.logging import logger


class UserService:
    """Service layer for user operations."""
    
    def __init__(self, session: AsyncSession):
        self.repository = UserRepository(session)
    
    async def get_user_by_id(self, user_id: int) -> Optional[UserPublic]:
        """Get user by ID."""
        user = await self.repository.get_by_id(user_id)
        if not user:
            return None
        return UserPublic.model_validate(user)
    
    async def get_user_by_email(self, email: str) -> Optional[UserPublic]:
        """Get user by email."""
        user = await self.repository.get_by_email(email)
        if not user:
            return None
        return UserPublic.model_validate(user)
    
    async def create_user(self, user_data: UserCreate) -> UserPublic:
        """Create a new user."""
        try:
            user = await self.repository.create(user_data)
            return UserPublic.model_validate(user)
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        except Exception as e:
            logger.error(f"Error in create_user: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create user"
            )
    
    async def update_user(self, user_id: int, user_data: UserUpdate) -> Optional[UserPublic]:
        """Update user information."""
        try:
            user = await self.repository.update(user_id, user_data)
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            return UserPublic.model_validate(user)
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error in update_user: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update user"
            )
    
    async def delete_user(self, user_id: int) -> bool:
        """Delete a user."""
        try:
            return await self.repository.delete(user_id)
        except Exception as e:
            logger.error(f"Error in delete_user: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to delete user"
            )
    
    async def list_users(
        self,
        page: int = 1,
        size: int = 20,
        active_only: bool = True
    ) -> UserList:
        """List users with pagination."""
        try:
            skip = (page - 1) * size
            users, total = await self.repository.list_users(
                skip=skip,
                limit=size,
                active_only=active_only
            )
            
            # Calculate pagination metadata
            pages = (total + size - 1) // size  # Ceiling division
            
            return UserList(
                users=[UserPublic.model_validate(user) for user in users],
                total=total,
                page=page,
                size=size,
                pages=pages
            )
        except Exception as e:
            logger.error(f"Error in list_users: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to list users"
            )
    
    async def update_last_login(self, user_id: int) -> None:
        """Update user's last login timestamp."""
        try:
            await self.repository.update_last_login(user_id)
        except Exception as e:
            logger.error(f"Error in update_last_login: {str(e)}")
            # Don't raise error for last login update failure
            pass