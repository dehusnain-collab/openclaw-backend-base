from datetime import timedelta
from typing import Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.repository.user_repository import UserRepository
from app.schemas.auth_schema import (
    LoginRequest,
    SignupRequest,
    Token,
    TokenPayload,
    AuthResponse,
)
from app.schemas.user_schema import UserCreate, UserPublic
from app.core.security import (
    verify_password,
    create_access_token,
    create_refresh_token,
    verify_token,
)
from app.core.config import settings
from app.core.logging import logger


class AuthService:
    """Service layer for authentication operations."""
    
    def __init__(self, session: AsyncSession):
        self.repository = UserRepository(session)
    
    async def authenticate_user(self, login_data: LoginRequest) -> Optional[Dict[str, Any]]:
        """Authenticate user with email and password."""
        try:
            # Get user by email
            user = await self.repository.get_by_email(login_data.email)
            if not user:
                return None
            
            # Check if user is active
            if not user.is_active:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Account is deactivated"
                )
            
            # Verify password
            if not verify_password(login_data.password, user.hashed_password):
                return None
            
            # Update last login
            await self.repository.update_last_login(user.id)
            
            # Prepare token payload
            token_payload = TokenPayload(
                sub=str(user.id),
                email=user.email,
                username=user.username,
                is_superuser=user.is_superuser,
            )
            
            return {
                "user": user,
                "token_payload": token_payload.model_dump()
            }
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error in authenticate_user: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Authentication failed"
            )
    
    async def login(self, login_data: LoginRequest) -> AuthResponse:
        """Login user and return tokens."""
        auth_result = await self.authenticate_user(login_data)
        if not auth_result:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        user = auth_result["user"]
        token_payload = auth_result["token_payload"]
        
        # Create tokens
        access_token = create_access_token(token_payload)
        refresh_token = create_refresh_token(token_payload)
        
        return AuthResponse(
            user=UserPublic.model_validate(user).model_dump(),
            tokens=Token(
                access_token=access_token,
                refresh_token=refresh_token,
                expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
            )
        )
    
    async def signup(self, signup_data: SignupRequest) -> AuthResponse:
        """Signup new user and return tokens."""
        try:
            # Convert to UserCreate schema
            user_create = UserCreate(
                email=signup_data.email,
                username=signup_data.username,
                password=signup_data.password,
                full_name=signup_data.full_name,
            )
            
            # Create user
            user = await self.repository.create(user_create)
            
            # Prepare token payload
            token_payload = TokenPayload(
                sub=str(user.id),
                email=user.email,
                username=user.username,
                is_superuser=user.is_superuser,
            )
            
            # Create tokens
            access_token = create_access_token(token_payload)
            refresh_token = create_refresh_token(token_payload)
            
            logger.info(f"New user signed up: {user.email} (ID: {user.id})")
            
            return AuthResponse(
                user=UserPublic.model_validate(user).model_dump(),
                tokens=Token(
                    access_token=access_token,
                    refresh_token=refresh_token,
                    expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
                )
            )
            
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
        except Exception as e:
            logger.error(f"Error in signup: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create user"
            )
    
    async def refresh_token(self, refresh_token: str) -> Token:
        """Refresh access token using refresh token."""
        try:
            # Verify refresh token
            payload = verify_token(refresh_token)
            
            # Check token type
            if payload.get("type") != "refresh":
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid token type"
                )
            
            # Get user
            user_id = int(payload.get("sub"))
            user = await self.repository.get_by_id(user_id)
            if not user or not user.is_active:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="User not found or inactive"
                )
            
            # Create new token payload
            token_payload = TokenPayload(
                sub=str(user.id),
                email=user.email,
                username=user.username,
                is_superuser=user.is_superuser,
            )
            
            # Create new tokens
            access_token = create_access_token(token_payload.model_dump())
            new_refresh_token = create_refresh_token(token_payload.model_dump())
            
            return Token(
                access_token=access_token,
                refresh_token=new_refresh_token,
                expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
            )
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error in refresh_token: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not refresh token"
            )
    
    async def get_current_user(self, token: str) -> UserPublic:
        """Get current user from token."""
        try:
            payload = verify_token(token)
            
            # Check token type
            if payload.get("type") != "access":
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid token type"
                )
            
            # Get user
            user_id = int(payload.get("sub"))
            user = await self.repository.get_by_id(user_id)
            if not user or not user.is_active:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="User not found or inactive"
                )
            
            return UserPublic.model_validate(user)
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error in get_current_user: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials"
            )