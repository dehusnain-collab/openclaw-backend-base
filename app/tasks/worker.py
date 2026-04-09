#!/usr/bin/env python3
"""
Celery worker entry point.

This module starts the Celery worker for background task processing.
"""

import os
import sys
from pathlib import Path

# Add the app directory to Python path
app_dir = Path(__file__).parent.parent
sys.path.insert(0, str(app_dir))

from app.core.celery_app import celery_app
from app.core.logging import logger


if __name__ == "__main__":
    logger.info("Starting Celery worker")
    
    # Start Celery worker
    argv = [
        "worker",
        "--loglevel=info",
        "--concurrency=4",  # Number of worker processes
        "--hostname=worker@%h",  # Worker hostname
        "--queues=default,emails,reports",  # Queue names
        "--max-tasks-per-child=1000",  # Restart worker after 1000 tasks
        "--time-limit=1800",  # 30 minute time limit per task
        "--soft-time-limit=1500",  # 25 minute soft time limit
    ]
    
    celery_app.start(argv)