from contextlib import asynccontextmanager
from fastapi import FastAPI, status
from fastapi.responses import JSONResponse
from fastapi.middleware.gzip import GZipMiddleware

from app.core.config import settings
from app.core.logging import logger
from app.core.middleware import setup_cors_middleware, LoggingMiddleware
from app.exceptions.handlers import setup_exception_handlers
from app.db.session import db_manager
from app.utils.redis_client import redis_client
from app.api.v1.routes import auth_routes, user_routes


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events.
    
    Handles:
    - Database connection initialization
    - Redis connection initialization
    - Background task initialization
    """
    # Startup
    logger.info("Starting OpenClaw Backend API")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    logger.info(f"Debug mode: {settings.DEBUG}")
    
    # Initialize connections
    try:
        # Database connection is lazy-loaded, no explicit startup needed
        logger.info("Database manager ready")
        
        # Redis connection test
        redis_test = await redis_client.get_client()
        await redis_test.ping()
        logger.info("Redis connection established")
        
    except Exception as e:
        logger.error(f"Startup error: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down OpenClaw Backend API")
    
    try:
        # Close Redis connections
        await redis_client.close()
        logger.info("Redis connections closed")
        
        # Close database connections
        await db_manager.close()
        logger.info("Database connections closed")
        
    except Exception as e:
        logger.error(f"Shutdown error: {e}")


# Create FastAPI application
app = FastAPI(
    title="OpenClaw Backend API",
    description="Production-grade FastAPI backend with Redis and Celery integration",
    version="1.0.0",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
    openapi_url="/openapi.json" if settings.DEBUG else None,
    lifespan=lifespan,
)

# Setup middleware
setup_cors_middleware(app)
app.add_middleware(LoggingMiddleware)
app.add_middleware(GZipMiddleware, minimum_size=1000)

# Setup exception handlers
setup_exception_handlers(app)

# Include API routers
app.include_router(
    auth_routes.router,
    prefix=settings.API_V1_PREFIX,
)

app.include_router(
    user_routes.router,
    prefix=settings.API_V1_PREFIX,
)


@app.get("/", include_in_schema=False)
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Welcome to OpenClaw Backend API",
        "version": "1.0.0",
        "docs": "/docs" if settings.DEBUG else None,
        "health": "/health",
        "api_prefix": settings.API_V1_PREFIX,
    }


@app.get("/health", tags=["health"])
async def health_check():
    """
    Health check endpoint.
    
    Returns overall system health status including:
    - API status
    - Database connectivity
    - Redis connectivity
    """
    health_status = {
        "status": "healthy",
        "service": "openclaw-backend",
        "version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat(),
        "checks": {},
    }
    
    # Check database connectivity
    try:
        # Simple database check
        async with db_manager.async_session_maker() as session:
            await session.execute("SELECT 1")
        health_status["checks"]["database"] = {
            "status": "healthy",
            "message": "Database connection OK",
        }
    except Exception as e:
        health_status["status"] = "degraded"
        health_status["checks"]["database"] = {
            "status": "unhealthy",
            "message": str(e),
        }
    
    # Check Redis connectivity
    try:
        redis_client_instance = await redis_client.get_client()
        await redis_client_instance.ping()
        health_status["checks"]["redis"] = {
            "status": "healthy",
            "message": "Redis connection OK",
        }
    except Exception as e:
        health_status["status"] = "degraded"
        health_status["checks"]["redis"] = {
            "status": "unhealthy",
            "message": str(e),
        }
    
    # Determine overall status
    if all(check["status"] == "healthy" for check in health_status["checks"].values()):
        health_status["status"] = "healthy"
    elif any(check["status"] == "unhealthy" for check in health_status["checks"].values()):
        health_status["status"] = "unhealthy"
    
    status_code = (
        status.HTTP_200_OK
        if health_status["status"] == "healthy"
        else status.HTTP_503_SERVICE_UNAVAILABLE
    )
    
    return JSONResponse(
        content=health_status,
        status_code=status_code,
    )


@app.get("/info", tags=["info"])
async def system_info():
    """
    System information endpoint.
    
    Returns system configuration and environment information.
    """
    return {
        "service": "OpenClaw Backend API",
        "version": "1.0.0",
        "environment": settings.ENVIRONMENT,
        "debug": settings.DEBUG,
        "api_prefix": settings.API_V1_PREFIX,
        "database_url": str(settings.DATABASE_URL).split("@")[0] + "@***",  # Mask password
        "redis_url": str(settings.REDIS_URL),
        "celery_broker": str(settings.CELERY_BROKER_URL),
        "timestamp": datetime.utcnow().isoformat(),
    }


# Import datetime after app definition
from datetime import datetime


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info" if settings.DEBUG else "warning",
    )