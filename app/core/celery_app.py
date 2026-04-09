from celery import Celery
from celery.schedules import crontab

from app.core.config import settings
from app.core.logging import logger


def create_celery_app() -> Celery:
    """Create and configure Celery application."""
    
    celery_app = Celery(
        "openclaw",
        broker=settings.CELERY_BROKER_URL.unicode_string(),
        backend=settings.CELERY_RESULT_BACKEND.unicode_string(),
        include=[
            "app.tasks.email_tasks",
            "app.tasks.background_tasks",
        ]
    )
    
    # Celery configuration
    celery_app.conf.update(
        task_serializer="json",
        accept_content=["json"],
        result_serializer="json",
        timezone="UTC",
        enable_utc=True,
        task_track_started=True,
        task_time_limit=30 * 60,  # 30 minutes
        task_soft_time_limit=25 * 60,  # 25 minutes
        worker_prefetch_multiplier=1,
        worker_max_tasks_per_child=1000,
        broker_connection_retry_on_startup=True,
        result_expires=3600,  # 1 hour
    )
    
    # Periodic tasks (beat schedule)
    celery_app.conf.beat_schedule = {
        "cleanup-old-sessions": {
            "task": "app.tasks.background_tasks.cleanup_old_sessions",
            "schedule": crontab(hour=3, minute=0),  # Daily at 3 AM
            "args": (),
        },
        "health-check": {
            "task": "app.tasks.background_tasks.health_check",
            "schedule": 300.0,  # Every 5 minutes
            "args": (),
        },
    }
    
    logger.info("Celery app configured successfully")
    return celery_app


# Create Celery app instance
celery_app = create_celery_app()