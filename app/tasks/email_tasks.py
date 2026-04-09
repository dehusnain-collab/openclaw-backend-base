import time
from typing import Dict, Any, Optional
from celery import Task
from celery.exceptions import MaxRetriesExceededError

from app.core.celery_app import celery_app
from app.core.logging import logger
from app.utils.redis_client import redis_client


class BaseTaskWithRetry(Task):
    """Base task with automatic retry and logging."""
    
    autoretry_for = (Exception,)
    max_retries = 3
    retry_backoff = True
    retry_backoff_max = 600  # 10 minutes
    retry_jitter = True
    
    def on_failure(self, exc, task_id, args, kwargs, einfo):
        """Handle task failure."""
        logger.error(
            f"Task {self.name} failed: {exc}",
            extra={
                "task_id": task_id,
                "args": args,
                "kwargs": kwargs,
                "exception": str(exc)
            }
        )
        super().on_failure(exc, task_id, args, kwargs, einfo)
    
    def on_success(self, retval, task_id, args, kwargs):
        """Handle task success."""
        logger.info(
            f"Task {self.name} completed successfully",
            extra={
                "task_id": task_id,
                "args": args,
                "kwargs": kwargs
            }
        )
        super().on_success(retval, task_id, args, kwargs)


@celery_app.task(
    base=BaseTaskWithRetry,
    name="send_welcome_email",
    bind=True,
    default_retry_delay=60,  # 1 minute
)
def send_welcome_email(
    self,
    user_id: int,
    user_email: str,
    user_name: str
) -> Dict[str, Any]:
    """
    Send welcome email to new user.
    
    Args:
        user_id: User ID
        user_email: User email address
        user_name: User name
    
    Returns:
        Dictionary with task result
    """
    try:
        logger.info(
            f"Sending welcome email to {user_email} (ID: {user_id})",
            extra={"user_id": user_id, "user_email": user_email}
        )
        
        # Simulate email sending (replace with actual email service)
        time.sleep(2)  # Simulate API call
        
        # Log success
        logger.info(
            f"Welcome email sent to {user_email}",
            extra={"user_id": user_id, "user_email": user_email}
        )
        
        # Store email sent status in Redis
        cache_key = f"email:welcome:{user_id}"
        await redis_client.set(
            cache_key,
            {"sent": True, "timestamp": time.time()},
            expire=86400  # 24 hours
        )
        
        return {
            "success": True,
            "user_id": user_id,
            "email": user_email,
            "task": "welcome_email",
            "timestamp": time.time()
        }
        
    except Exception as exc:
        logger.error(
            f"Failed to send welcome email to {user_email}: {exc}",
            extra={"user_id": user_id, "user_email": user_email}
        )
        
        # Retry the task
        try:
            raise self.retry(exc=exc)
        except MaxRetriesExceededError:
            logger.critical(
                f"Max retries exceeded for welcome email to {user_email}",
                extra={"user_id": user_id, "user_email": user_email}
            )
            return {
                "success": False,
                "error": str(exc),
                "user_id": user_id,
                "email": user_email,
                "task": "welcome_email",
                "timestamp": time.time()
            }


@celery_app.task(
    base=BaseTaskWithRetry,
    name="send_password_reset_email",
    bind=True,
    default_retry_delay=30,  # 30 seconds
)
def send_password_reset_email(
    self,
    user_email: str,
    reset_token: str,
    reset_url: Optional[str] = None
) -> Dict[str, Any]:
    """
    Send password reset email.
    
    Args:
        user_email: User email address
        reset_token: Password reset token
        reset_url: Optional reset URL (if not provided, token is sent)
    
    Returns:
        Dictionary with task result
    """
    try:
        logger.info(
            f"Sending password reset email to {user_email}",
            extra={"user_email": user_email}
        )
        
        # Simulate email sending
        time.sleep(1)
        
        # Store reset token in Redis for validation
        cache_key = f"password_reset:{reset_token}"
        await redis_client.set(
            cache_key,
            {"email": user_email, "used": False},
            expire=3600  # 1 hour
        )
        
        logger.info(
            f"Password reset email sent to {user_email}",
            extra={"user_email": user_email}
        )
        
        return {
            "success": True,
            "email": user_email,
            "task": "password_reset",
            "timestamp": time.time()
        }
        
    except Exception as exc:
        logger.error(
            f"Failed to send password reset email to {user_email}: {exc}",
            extra={"user_email": user_email}
        )
        
        try:
            raise self.retry(exc=exc)
        except MaxRetriesExceededError:
            logger.critical(
                f"Max retries exceeded for password reset email to {user_email}",
                extra={"user_email": user_email}
            )
            return {
                "success": False,
                "error": str(exc),
                "email": user_email,
                "task": "password_reset",
                "timestamp": time.time()
            }


@celery_app.task(
    base=BaseTaskWithRetry,
    name="send_notification_email",
    bind=True,
)
def send_notification_email(
    self,
    user_email: str,
    subject: str,
    template_name: str,
    template_data: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Send generic notification email.
    
    Args:
        user_email: Recipient email
        subject: Email subject
        template_name: Email template name
        template_data: Template data
    
    Returns:
        Dictionary with task result
    """
    try:
        logger.info(
            f"Sending notification email to {user_email}",
            extra={
                "user_email": user_email,
                "subject": subject,
                "template": template_name
            }
        )
        
        # Simulate email sending
        time.sleep(1)
        
        # Track email in Redis
        cache_key = f"email:notification:{hash(f'{user_email}:{subject}:{time.time()}')}"
        await redis_client.set(
            cache_key,
            {
                "email": user_email,
                "subject": subject,
                "template": template_name,
                "sent_at": time.time()
            },
            expire=604800  # 7 days
        )
        
        logger.info(
            f"Notification email sent to {user_email}",
            extra={
                "user_email": user_email,
                "subject": subject,
                "template": template_name
            }
        )
        
        return {
            "success": True,
            "email": user_email,
            "subject": subject,
            "template": template_name,
            "task": "notification_email",
            "timestamp": time.time()
        }
        
    except Exception as exc:
        logger.error(
            f"Failed to send notification email to {user_email}: {exc}",
            extra={
                "user_email": user_email,
                "subject": subject,
                "template": template_name
            }
        )
        
        try:
            raise self.retry(exc=exc)
        except MaxRetriesExceededError:
            logger.critical(
                f"Max retries exceeded for notification email to {user_email}",
                extra={
                    "user_email": user_email,
                    "subject": subject,
                    "template": template_name
                }
            )
            return {
                "success": False,
                "error": str(exc),
                "email": user_email,
                "subject": subject,
                "template": template_name,
                "task": "notification_email",
                "timestamp": time.time()
            }


@celery_app.task(
    base=BaseTaskWithRetry,
    name="bulk_email_send",
    bind=True,
    rate_limit="10/m"  # 10 emails per minute
)
def bulk_email_send(
    self,
    emails: list[str],
    subject: str,
    template_name: str,
    template_data: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Send bulk emails with rate limiting.
    
    Args:
        emails: List of recipient emails
        subject: Email subject
        template_name: Email template name
        template_data: Template data
    
    Returns:
        Dictionary with task result
    """
    try:
        logger.info(
            f"Sending bulk email to {len(emails)} recipients",
            extra={
                "recipient_count": len(emails),
                "subject": subject,
                "template": template_name
            }
        )
        
        results = []
        for email in emails:
            # Send individual email (could be optimized)
            result = send_notification_email.delay(
                email, subject, template_name, template_data
            )
            results.append({"email": email, "task_id": result.id})
        
        logger.info(
            f"Bulk email tasks queued for {len(emails)} recipients",
            extra={
                "recipient_count": len(emails),
                "subject": subject,
                "template": template_name
            }
        )
        
        return {
            "success": True,
            "recipient_count": len(emails),
            "subject": subject,
            "template": template_name,
            "tasks_queued": len(results),
            "task": "bulk_email_send",
            "timestamp": time.time()
        }
        
    except Exception as exc:
        logger.error(
            f"Failed to queue bulk email: {exc}",
            extra={
                "recipient_count": len(emails),
                "subject": subject,
                "template": template_name
            }
        )
        
        try:
            raise self.retry(exc=exc)
        except MaxRetriesExceededError:
            logger.critical(
                f"Max retries exceeded for bulk email",
                extra={
                    "recipient_count": len(emails),
                    "subject": subject,
                    "template": template_name
                }
            )
            return {
                "success": False,
                "error": str(exc),
                "recipient_count": len(emails),
                "subject": subject,
                "template": template_name,
                "task": "bulk_email_send",
                "timestamp": time.time()
            }