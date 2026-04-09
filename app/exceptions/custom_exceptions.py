from typing import Any, Dict, Optional
from fastapi import HTTPException, status


class OpenClawException(HTTPException):
    """Base exception for OpenClaw application."""
    
    def __init__(
        self,
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail: Any = None,
        headers: Optional[Dict[str, str]] = None,
        error_code: Optional[str] = None,
        extra_data: Optional[Dict[str, Any]] = None
    ):
        super().__init__(status_code=status_code, detail=detail, headers=headers)
        self.error_code = error_code
        self.extra_data = extra_data or {}


class AuthenticationError(OpenClawException):
    """Authentication related errors."""
    
    def __init__(
        self,
        detail: str = "Authentication failed",
        error_code: str = "AUTH_ERROR",
        extra_data: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers={"WWW-Authenticate": "Bearer"},
            error_code=error_code,
            extra_data=extra_data
        )


class AuthorizationError(OpenClawException):
    """Authorization related errors."""
    
    def __init__(
        self,
        detail: str = "Insufficient permissions",
        error_code: str = "AUTHZ_ERROR",
        extra_data: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail,
            error_code=error_code,
            extra_data=extra_data
        )


class ValidationError(OpenClawException):
    """Validation related errors."""
    
    def __init__(
        self,
        detail: str = "Validation failed",
        error_code: str = "VALIDATION_ERROR",
        extra_data: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail,
            error_code=error_code,
            extra_data=extra_data
        )


class NotFoundError(OpenClawException):
    """Resource not found errors."""
    
    def __init__(
        self,
        detail: str = "Resource not found",
        error_code: str = "NOT_FOUND",
        extra_data: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail,
            error_code=error_code,
            extra_data=extra_data
        )


class ConflictError(OpenClawException):
    """Resource conflict errors."""
    
    def __init__(
        self,
        detail: str = "Resource conflict",
        error_code: str = "CONFLICT",
        extra_data: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=detail,
            error_code=error_code,
            extra_data=extra_data
        )


class RateLimitError(OpenClawException):
    """Rate limiting errors."""
    
    def __init__(
        self,
        detail: str = "Rate limit exceeded",
        error_code: str = "RATE_LIMIT",
        retry_after: Optional[int] = None,
        extra_data: Optional[Dict[str, Any]] = None
    ):
        headers = {}
        if retry_after:
            headers["Retry-After"] = str(retry_after)
        
        super().__init__(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=detail,
            headers=headers,
            error_code=error_code,
            extra_data=extra_data
        )


class DatabaseError(OpenClawException):
    """Database related errors."""
    
    def __init__(
        self,
        detail: str = "Database error occurred",
        error_code: str = "DB_ERROR",
        extra_data: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=detail,
            error_code=error_code,
            extra_data=extra_data
        )


class ExternalServiceError(OpenClawException):
    """External service errors."""
    
    def __init__(
        self,
        detail: str = "External service error",
        error_code: str = "EXTERNAL_SERVICE_ERROR",
        extra_data: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=detail,
            error_code=error_code,
            extra_data=extra_data
        )


class CacheError(OpenClawException):
    """Cache related errors."""
    
    def __init__(
        self,
        detail: str = "Cache error occurred",
        error_code: str = "CACHE_ERROR",
        extra_data: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=detail,
            error_code=error_code,
            extra_data=extra_data
        )


class CeleryError(OpenClawException):
    """Celery task errors."""
    
    def __init__(
        self,
        detail: str = "Background task error",
        error_code: str = "CELERY_ERROR",
        extra_data: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=detail,
            error_code=error_code,
            extra_data=extra_data
        )


class ConfigurationError(OpenClawException):
    """Configuration errors."""
    
    def __init__(
        self,
        detail: str = "Configuration error",
        error_code: str = "CONFIG_ERROR",
        extra_data: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=detail,
            error_code=error_code,
            extra_data=extra_data
        )


class BusinessLogicError(OpenClawException):
    """Business logic errors."""
    
    def __init__(
        self,
        detail: str = "Business logic error",
        error_code: str = "BUSINESS_ERROR",
        extra_data: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=detail,
            error_code=error_code,
            extra_data=extra_data
        )


# Specific business exceptions
class UserAlreadyExistsError(ConflictError):
    """User already exists error."""
    
    def __init__(self, email: str, username: str):
        super().__init__(
            detail=f"User with email {email} or username {username} already exists",
            error_code="USER_EXISTS",
            extra_data={"email": email, "username": username}
        )


class InvalidCredentialsError(AuthenticationError):
    """Invalid credentials error."""
    
    def __init__(self):
        super().__init__(
            detail="Invalid email or password",
            error_code="INVALID_CREDENTIALS"
        )


class AccountDeactivatedError(AuthenticationError):
    """Account deactivated error."""
    
    def __init__(self):
        super().__init__(
            detail="Account is deactivated",
            error_code="ACCOUNT_DEACTIVATED"
        )


class InvalidTokenError(AuthenticationError):
    """Invalid token error."""
    
    def __init__(self):
        super().__init__(
            detail="Invalid or expired token",
            error_code="INVALID_TOKEN"
        )


class InsufficientPermissionsError(AuthorizationError):
    """Insufficient permissions error."""
    
    def __init__(self, required_permission: str):
        super().__init__(
            detail=f"Insufficient permissions. Required: {required_permission}",
            error_code="INSUFFICIENT_PERMISSIONS",
            extra_data={"required_permission": required_permission}
        )