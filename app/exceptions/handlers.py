import traceback
from typing import Any, Dict, Union
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError
from redis.exceptions import RedisError
from celery.exceptions import CeleryError as CeleryException

from app.exceptions.custom_exceptions import OpenClawException
from app.core.logging import logger


async def openclaw_exception_handler(
    request: Request,
    exc: OpenClawException
) -> JSONResponse:
    """
    Handle OpenClaw custom exceptions.
    
    Returns a structured error response with error code and extra data.
    """
    error_response: Dict[str, Any] = {
        "success": False,
        "error": {
            "code": exc.error_code or "UNKNOWN_ERROR",
            "message": str(exc.detail),
            "type": exc.__class__.__name__,
        }
    }
    
    # Add extra data if available
    if exc.extra_data:
        error_response["error"]["data"] = exc.extra_data
    
    # Log the error
    logger.error(
        f"OpenClawException: {exc.error_code} - {exc.detail}",
        extra={
            "status_code": exc.status_code,
            "error_code": exc.error_code,
            "path": request.url.path,
            "method": request.method,
            "extra_data": exc.extra_data,
        }
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response,
        headers=exc.headers
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
) -> JSONResponse:
    """
    Handle request validation errors.
    
    Formats Pydantic validation errors into a consistent response structure.
    """
    errors = []
    for error in exc.errors():
        errors.append({
            "field": " -> ".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "type": error["type"],
        })
    
    error_response = {
        "success": False,
        "error": {
            "code": "VALIDATION_ERROR",
            "message": "Request validation failed",
            "type": "ValidationError",
            "details": errors,
        }
    }
    
    logger.warning(
        f"Validation error: {errors}",
        extra={
            "path": request.url.path,
            "method": request.method,
            "errors": errors,
        }
    )
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=error_response,
    )


async def sqlalchemy_exception_handler(
    request: Request,
    exc: SQLAlchemyError
) -> JSONResponse:
    """
    Handle SQLAlchemy database errors.
    """
    error_response = {
        "success": False,
        "error": {
            "code": "DATABASE_ERROR",
            "message": "A database error occurred",
            "type": "DatabaseError",
        }
    }
    
    # Log full error in development, sanitized in production
    if request.app.debug:
        error_response["error"]["details"] = str(exc)
        logger.error(
            f"SQLAlchemy error: {exc}",
            extra={
                "path": request.url.path,
                "method": request.method,
                "traceback": traceback.format_exc(),
            }
        )
    else:
        logger.error(
            "Database error occurred",
            extra={
                "path": request.url.path,
                "method": request.method,
                "error_type": exc.__class__.__name__,
            }
        )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response,
    )


async def redis_exception_handler(
    request: Request,
    exc: RedisError
) -> JSONResponse:
    """
    Handle Redis errors.
    """
    error_response = {
        "success": False,
        "error": {
            "code": "CACHE_ERROR",
            "message": "A cache error occurred",
            "type": "CacheError",
        }
    }
    
    logger.error(
        f"Redis error: {exc}",
        extra={
            "path": request.url.path,
            "method": request.method,
            "error_type": exc.__class__.__name__,
        }
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response,
    )


async def celery_exception_handler(
    request: Request,
    exc: CeleryException
) -> JSONResponse:
    """
    Handle Celery task errors.
    """
    error_response = {
        "success": False,
        "error": {
            "code": "BACKGROUND_TASK_ERROR",
            "message": "A background task error occurred",
            "type": "BackgroundTaskError",
        }
    }
    
    logger.error(
        f"Celery error: {exc}",
        extra={
            "path": request.url.path,
            "method": request.method,
            "error_type": exc.__class__.__name__,
        }
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response,
    )


async def generic_exception_handler(
    request: Request,
    exc: Exception
) -> JSONResponse:
    """
    Handle all other unhandled exceptions.
    """
    error_response = {
        "success": False,
        "error": {
            "code": "INTERNAL_SERVER_ERROR",
            "message": "An internal server error occurred",
            "type": "InternalServerError",
        }
    }
    
    # Include details in development
    if request.app.debug:
        error_response["error"]["details"] = str(exc)
        error_response["error"]["traceback"] = traceback.format_exc().split("\n")
    
    # Log the full error
    logger.error(
        f"Unhandled exception: {exc}",
        extra={
            "path": request.url.path,
            "method": request.method,
            "traceback": traceback.format_exc(),
            "exception_type": exc.__class__.__name__,
        }
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response,
    )


def setup_exception_handlers(app: FastAPI) -> None:
    """
    Register all exception handlers with the FastAPI application.
    """
    # Custom exceptions
    app.add_exception_handler(OpenClawException, openclaw_exception_handler)
    
    # Framework exceptions
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    
    # Database exceptions
    app.add_exception_handler(SQLAlchemyError, sqlalchemy_exception_handler)
    
    # Cache exceptions
    app.add_exception_handler(RedisError, redis_exception_handler)
    
    # Celery exceptions
    app.add_exception_handler(CeleryException, celery_exception_handler)
    
    # Generic exception handler (must be last)
    app.add_exception_handler(Exception, generic_exception_handler)
    
    logger.info("Exception handlers registered")