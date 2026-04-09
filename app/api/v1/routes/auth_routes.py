from typing import Dict, Any
from fastapi import APIRouter, Depends, status, BackgroundTasks
from fastapi.security import HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.services.auth_service import AuthService
from app.schemas.auth_schema import (
    LoginRequest,
    SignupRequest,
    RefreshTokenRequest,
    AuthResponse,
    Token,
)
from app.api.v1.deps import (
    get_auth_service,
    get_current_user,
    rate_limit_auth,
)
from app.schemas.user_schema import UserPublic
from app.tasks.email_tasks import send_welcome_email
from app.core.logging import logger


router = APIRouter(prefix="/auth", tags=["authentication"])
security = HTTPBearer()


@router.post(
    "/login",
    response_model=AuthResponse,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(rate_limit_auth)],
    summary="User login",
    description="Authenticate user with email and password, return JWT tokens."
)
async def login(
    login_data: LoginRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> AuthResponse:
    """
    Login endpoint.
    
    Authenticates user credentials and returns access/refresh tokens.
    """
    logger.info(f"Login attempt for email: {login_data.email}")
    return await auth_service.login(login_data)


@router.post(
    "/signup",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit_auth)],
    summary="User signup",
    description="Create a new user account and return JWT tokens."
)
async def signup(
    signup_data: SignupRequest,
    background_tasks: BackgroundTasks,
    auth_service: AuthService = Depends(get_auth_service),
) -> AuthResponse:
    """
    Signup endpoint.
    
    Creates a new user account and triggers welcome email.
    """
    logger.info(f"Signup attempt for email: {signup_data.email}")
    
    # Create user and get tokens
    auth_response = await auth_service.signup(signup_data)
    
    # Trigger welcome email in background
    background_tasks.add_task(
        send_welcome_email.delay,
        user_id=auth_response.user["id"],
        user_email=auth_response.user["email"],
        user_name=auth_response.user.get("full_name") or auth_response.user["username"]
    )
    
    logger.info(f"User signed up successfully: {signup_data.email}")
    return auth_response


@router.post(
    "/refresh",
    response_model=Token,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(rate_limit_auth)],
    summary="Refresh token",
    description="Refresh access token using a valid refresh token."
)
async def refresh_token(
    refresh_data: RefreshTokenRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> Token:
    """
    Refresh token endpoint.
    
    Generates new access and refresh tokens using a valid refresh token.
    """
    logger.info("Refresh token request")
    return await auth_service.refresh_token(refresh_data.refresh_token)


@router.post(
    "/logout",
    status_code=status.HTTP_200_OK,
    summary="User logout",
    description="Logout user (client should discard tokens)."
)
async def logout(
    current_user: UserPublic = Depends(get_current_user),
) -> Dict[str, Any]:
    """
    Logout endpoint.
    
    Note: Since JWT is stateless, the client should discard the tokens.
    In a production system, you might want to implement token blacklisting.
    """
    logger.info(f"User logout: {current_user.email}")
    return {
        "success": True,
        "message": "Logged out successfully",
        "user_id": current_user.id,
        "email": current_user.email,
    }


@router.get(
    "/me",
    response_model=UserPublic,
    status_code=status.HTTP_200_OK,
    summary="Get current user",
    description="Get current authenticated user's profile."
)
async def get_me(
    current_user: UserPublic = Depends(get_current_user),
) -> UserPublic:
    """
    Get current user endpoint.
    
    Returns the profile of the currently authenticated user.
    """
    return current_user


@router.get(
    "/health",
    status_code=status.HTTP_200_OK,
    summary="Auth health check",
    description="Check authentication service health."
)
async def auth_health() -> Dict[str, Any]:
    """
    Authentication health check endpoint.
    
    Returns basic health status of the authentication service.
    """
    return {
        "status": "healthy",
        "service": "authentication",
        "timestamp": datetime.utcnow().isoformat(),
    }


# Import datetime after router definition
from datetime import datetime