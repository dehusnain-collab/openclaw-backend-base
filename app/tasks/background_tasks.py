import time
from datetime import datetime, timedelta
from typing import Dict, Any, List
from celery import Task

from app.core.celery_app import celery_app
from app.core.logging import logger
from app.utils.redis_client import redis_client


class HealthCheckTask(Task):
    """Task for system health checks."""
    
    def run(self, *args, **kwargs) -> Dict[str, Any]:
        """Perform system health check."""
        try:
            start_time = time.time()
            
            # Check Redis connection
            redis_ok = False
            try:
                # Try to set and get a test key
                test_key = "health:test"
                test_value = {"timestamp": time.time()}
                await redis_client.set(test_key, test_value, expire=10)
                retrieved = await redis_client.get(test_key)
                redis_ok = retrieved is not None
                await redis_client.delete(test_key)
            except Exception as e:
                logger.error(f"Redis health check failed: {e}")
            
            # Calculate execution time
            execution_time = time.time() - start_time
            
            health_status = {
                "status": "healthy" if redis_ok else "degraded",
                "timestamp": datetime.utcnow().isoformat(),
                "checks": {
                    "redis": {
                        "status": "ok" if redis_ok else "failed",
                        "response_time": execution_time
                    }
                },
                "system": {
                    "timestamp": time.time(),
                    "execution_time": execution_time
                }
            }
            
            # Store health check result in Redis
            health_key = "system:health:latest"
            await redis_client.set(
                health_key,
                health_status,
                expire=300  # 5 minutes
            )
            
            logger.info(
                f"Health check completed: {health_status['status']}",
                extra=health_status
            )
            
            return health_status
            
        except Exception as exc:
            logger.error(f"Health check task failed: {exc}")
            return {
                "status": "unhealthy",
                "timestamp": datetime.utcnow().isoformat(),
                "error": str(exc)
            }


@celery_app.task(
    base=HealthCheckTask,
    name="health_check",
)
def health_check() -> Dict[str, Any]:
    """Health check task wrapper."""
    return HealthCheckTask().run()


@celery_app.task(
    name="cleanup_old_sessions",
)
def cleanup_old_sessions() -> Dict[str, Any]:
    """
    Clean up old sessions and temporary data from Redis.
    
    This task runs periodically to remove expired session data,
    old cache entries, and other temporary data.
    """
    try:
        start_time = time.time()
        logger.info("Starting cleanup of old sessions")
        
        # Define patterns to clean up
        patterns_to_clean = [
            "session:*",  # Session data
            "cache:*",    # General cache
            "temp:*",     # Temporary data
            "lock:*",     # Old locks
        ]
        
        deleted_count = 0
        for pattern in patterns_to_clean:
            deleted = await redis_client.flush_cache_pattern(pattern)
            deleted_count += deleted
        
        execution_time = time.time() - start_time
        
        result = {
            "success": True,
            "deleted_keys": deleted_count,
            "execution_time": execution_time,
            "timestamp": datetime.utcnow().isoformat(),
            "task": "cleanup_old_sessions"
        }
        
        logger.info(
            f"Cleanup completed: deleted {deleted_count} keys in {execution_time:.2f}s",
            extra=result
        )
        
        return result
        
    except Exception as exc:
        logger.error(f"Cleanup task failed: {exc}")
        return {
            "success": False,
            "error": str(exc),
            "timestamp": datetime.utcnow().isoformat(),
            "task": "cleanup_old_sessions"
        }


@celery_app.task(
    name="update_statistics",
)
def update_statistics() -> Dict[str, Any]:
    """
    Update system statistics in Redis.
    
    This task aggregates and stores system metrics for monitoring.
    """
    try:
        start_time = time.time()
        logger.info("Updating system statistics")
        
        # Get current timestamp
        now = datetime.utcnow()
        hour_key = f"stats:hour:{now.strftime('%Y-%m-%d-%H')}"
        day_key = f"stats:day:{now.strftime('%Y-%m-%d')}"
        
        # Update hourly statistics
        hourly_stats = await redis_client.hgetall(hour_key) or {}
        
        # Increment request count (example metric)
        current_count = int(hourly_stats.get("request_count", 0))
        await redis_client.hset(hour_key, "request_count", current_count + 1)
        await redis_client.hset(hour_key, "last_updated", now.isoformat())
        await redis_client.expire(hour_key, 86400)  # 24 hours
        
        # Update daily statistics
        daily_stats = await redis_client.hgetall(day_key) or {}
        daily_count = int(daily_stats.get("request_count", 0))
        await redis_client.hset(day_key, "request_count", daily_count + 1)
        await redis_client.hset(day_key, "last_updated", now.isoformat())
        await redis_client.expire(day_key, 604800)  # 7 days
        
        execution_time = time.time() - start_time
        
        result = {
            "success": True,
            "hourly_key": hour_key,
            "daily_key": day_key,
            "execution_time": execution_time,
            "timestamp": now.isoformat(),
            "task": "update_statistics"
        }
        
        logger.info(
            f"Statistics updated in {execution_time:.2f}s",
            extra=result
        )
        
        return result
        
    except Exception as exc:
        logger.error(f"Statistics update failed: {exc}")
        return {
            "success": False,
            "error": str(exc),
            "timestamp": datetime.utcnow().isoformat(),
            "task": "update_statistics"
        }


@celery_app.task(
    name="process_background_job",
    bind=True,
    max_retries=3,
    default_retry_delay=30,
)
def process_background_job(
    self,
    job_type: str,
    job_data: Dict[str, Any],
    priority: int = 1
) -> Dict[str, Any]:
    """
    Process a generic background job.
    
    Args:
        job_type: Type of job to process
        job_data: Job-specific data
        priority: Job priority (1=high, 5=low)
    
    Returns:
        Dictionary with job result
    """
    try:
        start_time = time.time()
        job_id = job_data.get("job_id", f"job_{int(time.time())}")
        
        logger.info(
            f"Processing background job: {job_type}",
            extra={
                "job_id": job_id,
                "job_type": job_type,
                "priority": priority
            }
        )
        
        # Simulate job processing based on type
        time.sleep(1)  # Simulate work
        
        # Store job result in Redis
        result_key = f"job:result:{job_id}"
        result = {
            "job_id": job_id,
            "job_type": job_type,
            "status": "completed",
            "result": {"processed": True, "data": job_data},
            "execution_time": time.time() - start_time,
            "completed_at": datetime.utcnow().isoformat()
        }
        
        await redis_client.set(
            result_key,
            result,
            expire=3600  # 1 hour
        )
        
        logger.info(
            f"Background job completed: {job_id}",
            extra=result
        )
        
        return result
        
    except Exception as exc:
        logger.error(
            f"Background job failed: {exc}",
            extra={
                "job_type": job_type,
                "job_data": job_data,
                "priority": priority
            }
        )
        
        try:
            raise self.retry(exc=exc)
        except Exception:
            # Store failure result
            result_key = f"job:result:{job_data.get('job_id', 'unknown')}"
            failure_result = {
                "job_id": job_data.get("job_id", "unknown"),
                "job_type": job_type,
                "status": "failed",
                "error": str(exc),
                "failed_at": datetime.utcnow().isoformat()
            }
            
            await redis_client.set(
                result_key,
                failure_result,
                expire=3600  # 1 hour
            )
            
            return failure_result


@celery_app.task(
    name="generate_report",
)
def generate_report(
    report_type: str,
    start_date: str,
    end_date: str,
    format: str = "json"
) -> Dict[str, Any]:
    """
    Generate a system report.
    
    Args:
        report_type: Type of report (users, activity, etc.)
        start_date: Start date in ISO format
        end_date: End date in ISO format
        format: Output format (json, csv, pdf)
    
    Returns:
        Dictionary with report data
    """
    try:
        start_time = time.time()
        report_id = f"report_{int(time.time())}"
        
        logger.info(
            f"Generating {report_type} report",
            extra={
                "report_id": report_id,
                "report_type": report_type,
                "start_date": start_date,
                "end_date": end_date,
                "format": format
            }
        )
        
        # Simulate report generation
        time.sleep(3)  # Simulate data processing
        
        # Generate mock report data
        report_data = {
            "report_id": report_id,
            "type": report_type,
            "period": {
                "start": start_date,
                "end": end_date
            },
            "generated_at": datetime.utcnow().isoformat(),
            "data": {
                "summary": {
                    "total_items": 100,
                    "processed_items": 100,
                    "success_rate": 0.95
                },
                "details": [
                    {"item": f"item_{i}", "value": i * 10}
                    for i in range(10)
                ]
            },
            "format": format,
            "execution_time": time.time() - start_time
        }
        
        # Store report in Redis
        report_key = f"report:{report_id}"
        await redis_client.set(
            report_key,
            report_data,
            expire=86400  # 24 hours
        )
        
        logger.info(
            f"Report generated: {report_id}",
            extra={"report_id": report_id, "execution_time": report_data["execution_time"]}
        )
        
        return {
            "success": True,
            "report_id": report_id,
            "report_key": report_key,
            "execution_time": report_data["execution_time"],
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as exc:
        logger.error(f"Report generation failed: {exc}")
        return {
            "success": False,
            "error": str(exc),
            "report_type": report_type,
            "timestamp": datetime.utcnow().isoformat()
        }