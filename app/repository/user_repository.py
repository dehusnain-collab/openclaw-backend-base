from typing import Optional, List, Tuple
from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.user_model import User
from app.schemas.user_schema import UserCreate, UserUpdate
from app.core.security import get_password_hash
from app.core.logging import logger


class UserRepository:
    """Repository for user database operations."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def get_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID."""
        try:
            stmt = select(User).where(User.id == user_id)
            result = await self.session.execute(stmt)
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Error getting user by ID {user_id}: {str(e)}")
            raise
    
    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        try:
            stmt = select(User).where(User.email == email)
            result = await self.session.execute(stmt)
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Error getting user by email {email}: {str(e)}")
            raise
    
    async def get_by_username(self, username: str) -> Optional[User]:
        """Get user by username."""
        try:
            stmt = select(User).where(User.username == username)
            result = await self.session.execute(stmt)
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Error getting user by username {username}: {str(e)}")
            raise
    
    async def create(self, user_data: UserCreate) -> User:
        """Create a new user."""
        try:
            # Check if user already exists
            existing_user = await self.get_by_email(user_data.email)
            if existing_user:
                raise ValueError(f"User with email {user_data.email} already exists")
            
            existing_username = await self.get_by_username(user_data.username)
            if existing_username:
                raise ValueError(f"User with username {user_data.username} already exists")
            
            # Create user instance
            hashed_password = get_password_hash(user_data.password)
            user = User(
                email=user_data.email,
                username=user_data.username,
                full_name=user_data.full_name,
                hashed_password=hashed_password,
                is_active=True,
                is_verified=False,
                is_superuser=False,
            )
            
            self.session.add(user)
            await self.session.commit()
            await self.session.refresh(user)
            
            logger.info(f"User created: {user.email} (ID: {user.id})")
            return user
            
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error creating user: {str(e)}")
            raise
    
    async def update(self, user_id: int, user_data: UserUpdate) -> Optional[User]:
        """Update user information."""
        try:
            # Get user
            user = await self.get_by_id(user_id)
            if not user:
                return None
            
            # Update fields
            update_data = user_data.dict(exclude_unset=True)
            
            # Check for email/username conflicts
            if "email" in update_data and update_data["email"] != user.email:
                existing = await self.get_by_email(update_data["email"])
                if existing and existing.id != user_id:
                    raise ValueError(f"Email {update_data['email']} already in use")
            
            if "username" in update_data and update_data["username"] != user.username:
                existing = await self.get_by_username(update_data["username"])
                if existing and existing.id != user_id:
                    raise ValueError(f"Username {update_data['username']} already in use")
            
            # Apply updates
            for field, value in update_data.items():
                setattr(user, field, value)
            
            await self.session.commit()
            await self.session.refresh(user)
            
            logger.info(f"User updated: {user.email} (ID: {user.id})")
            return user
            
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error updating user {user_id}: {str(e)}")
            raise
    
    async def delete(self, user_id: int) -> bool:
        """Delete a user."""
        try:
            user = await self.get_by_id(user_id)
            if not user:
                return False
            
            await self.session.delete(user)
            await self.session.commit()
            
            logger.info(f"User deleted: ID {user_id}")
            return True
            
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error deleting user {user_id}: {str(e)}")
            raise
    
    async def list_users(
        self,
        skip: int = 0,
        limit: int = 100,
        active_only: bool = True
    ) -> Tuple[List[User], int]:
        """List users with pagination."""
        try:
            # Build query
            query = select(User)
            
            if active_only:
                query = query.where(User.is_active == True)
            
            # Get total count
            count_query = select(func.count()).select_from(query.subquery())
            count_result = await self.session.execute(count_query)
            total = count_result.scalar()
            
            # Get paginated results
            query = query.offset(skip).limit(limit).order_by(User.created_at.desc())
            result = await self.session.execute(query)
            users = result.scalars().all()
            
            return users, total
            
        except Exception as e:
            logger.error(f"Error listing users: {str(e)}")
            raise
    
    async def update_last_login(self, user_id: int) -> None:
        """Update user's last login timestamp."""
        try:
            stmt = (
                update(User)
                .where(User.id == user_id)
                .values(last_login=func.now())
            )
            await self.session.execute(stmt)
            await self.session.commit()
            
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error updating last login for user {user_id}: {str(e)}")
            raise


# Import func after class definition
from sqlalchemy import func