"""
Rate Limiting Configuration
Implements request rate limiting per IP and per user
"""

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi import FastAPI

# Initialize limiter
limiter = Limiter(key_func=get_remote_address)


def setup_rate_limiting(app: FastAPI):
    """
    Setup rate limiting for FastAPI app
    
    Args:
        app: FastAPI application
    """
    # Add rate limiter error handler
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


# Rate limit configurations
RATE_LIMITS = {
    # Authentication endpoints
    "auth_register": "5/minute",        # 5 registrations per minute
    "auth_login": "10/minute",          # 10 login attempts per minute
    "auth_refresh": "30/minute",        # 30 refresh attempts per minute
    
    # API endpoints
    "api_read": "100/minute",           # 100 reads per minute
    "api_write": "30/minute",           # 30 writes per minute
    "api_analysis": "10/minute",        # 10 analyses per minute
    
    # Public endpoints
    "public_search": "50/minute",       # 50 searches per minute
    
    # Admin endpoints
    "admin_operations": "5/minute",     # 5 admin operations per minute
}


# IP-specific limits (for blocking abuse)
SUSPICIOUS_IP_LIMITS = {
    "default": "10/minute",             # Default suspicious limit
}


def get_rate_limit(endpoint_type: str, user_id: int | None = None) -> str:
    """
    Get appropriate rate limit for endpoint
    
    Args:
        endpoint_type: Type of endpoint
        user_id: User ID (if authenticated)
        
    Returns:
        Rate limit string (e.g., "100/minute")
    """
    if user_id is None:
        # Non-authenticated users get lower limits
        return RATE_LIMITS.get(endpoint_type, "50/minute")
    else:
        # Authenticated users get higher limits
        return RATE_LIMITS.get(endpoint_type, "100/minute")
