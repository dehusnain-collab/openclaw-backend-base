import hashlib
import random
import string
from datetime import datetime, timezone
from typing import Any, Dict, Optional
from uuid import uuid4

from app.core.config import settings
from app.core.logging import logger


def generate_uuid() -> str:
    """Generate a UUID string."""
    return str(uuid4())


def generate_random_string(length: int = 32) -> str:
    """Generate a random string of specified length."""
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))


def generate_secure_token(length: int = 64) -> str:
    """Generate a cryptographically secure token."""
    return hashlib.sha256(generate_random_string(length).encode()).hexdigest()


def hash_string(value: str) -> str:
    """Hash a string using SHA-256."""
    return hashlib.sha256(value.encode()).hexdigest()


def get_current_timestamp() -> datetime:
    """Get current UTC timestamp."""
    return datetime.now(timezone.utc)


def format_timestamp(timestamp: datetime) -> str:
    """Format timestamp to ISO string."""
    return timestamp.isoformat()


def parse_timestamp(timestamp_str: str) -> Optional[datetime]:
    """Parse ISO timestamp string to datetime."""
    try:
        return datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
    except (ValueError, TypeError):
        return None


def mask_email(email: str) -> str:
    """Mask email address for logging."""
    if '@' not in email:
        return email
    
    local_part, domain = email.split('@', 1)
    
    if len(local_part) <= 2:
        masked_local = '*' * len(local_part)
    else:
        masked_local = local_part[0] + '*' * (len(local_part) - 2) + local_part[-1]
    
    return f"{masked_local}@{domain}"


def mask_phone(phone: str) -> str:
    """Mask phone number for logging."""
    if len(phone) <= 4:
        return '*' * len(phone)
    
    return phone[:2] + '*' * (len(phone) - 4) + phone[-2:]


def sanitize_dict(data: Dict[str, Any]) -> Dict[str, Any]:
    """Sanitize dictionary by masking sensitive fields."""
    sanitized = data.copy()
    
    # Mask sensitive fields
    if 'email' in sanitized and isinstance(sanitized['email'], str):
        sanitized['email'] = mask_email(sanitized['email'])
    
    if 'phone' in sanitized and isinstance(sanitized['phone'], str):
        sanitized['phone'] = mask_phone(sanitized['phone'])
    
    if 'password' in sanitized:
        sanitized['password'] = '***'
    
    if 'token' in sanitized:
        sanitized['token'] = '***'
    
    if 'access_token' in sanitized:
        sanitized['access_token'] = '***'
    
    if 'refresh_token' in sanitized:
        sanitized['refresh_token'] = '***'
    
    return sanitized


def calculate_age(birth_date: datetime) -> int:
    """Calculate age from birth date."""
    today = get_current_timestamp()
    age = today.year - birth_date.year
    
    # Adjust if birthday hasn't occurred this year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        age -= 1
    
    return age


def format_bytes(size: int) -> str:
    """Format bytes to human readable string."""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024.0:
            return f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{size:.2f} PB"


def validate_url(url: str) -> bool:
    """Validate URL format."""
    import re
    pattern = re.compile(
        r'^(https?://)'  # http:// or https://
        r'(([A-Z0-9][A-Z0-9_-]*)(\.[A-Z0-9][A-Z0-9_-]*)+)'  # domain
        r'(:[0-9]+)?'  # optional port
        r'(/.*)?$',  # optional path
        re.IGNORECASE
    )
    return bool(pattern.match(url))


def truncate_string(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """Truncate string to maximum length."""
    if len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix


def chunk_list(lst: list, chunk_size: int) -> list[list]:
    """Split list into chunks of specified size."""
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]


def get_environment_info() -> Dict[str, Any]:
    """Get environment information."""
    return {
        "environment": settings.ENVIRONMENT,
        "debug": settings.DEBUG,
        "api_prefix": settings.API_V1_PREFIX,
        "timestamp": get_current_timestamp().isoformat(),
    }