from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class Token(BaseModel):
    """JWT token schema."""
    
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class TokenPayload(BaseModel):
    """JWT token payload schema."""
    
    sub: str  # Subject (user ID)
    email: str
    username: str
    is_superuser: bool = False
    exp: int  # Expiration timestamp


class LoginRequest(BaseModel):
    """Login request schema."""
    
    email: EmailStr
    password: str = Field(..., min_length=1)


class RefreshTokenRequest(BaseModel):
    """Refresh token request schema."""
    
    refresh_token: str


class SignupRequest(BaseModel):
    """Signup request schema."""
    
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=100)
    password: str = Field(..., min_length=8, max_length=100)
    full_name: Optional[str] = Field(None, max_length=255)


class AuthResponse(BaseModel):
    """Authentication response schema."""
    
    user: dict
    tokens: Token


class LogoutRequest(BaseModel):
    """Logout request schema."""
    
    refresh_token: Optional[str] = None


class ForgotPasswordRequest(BaseModel):
    """Forgot password request schema."""
    
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    """Reset password request schema."""
    
    token: str
    new_password: str = Field(..., min_length=8, max_length=100)