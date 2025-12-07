"""
Monitoring and Metrics Module
Prometheus metrics for API monitoring
"""

from prometheus_client import Counter, Histogram, Gauge, generate_latest, REGISTRY
from functools import wraps
import time
from datetime import datetime

# ============================================================================
# METRICS DEFINITIONS
# ============================================================================

# Request metrics
request_count = Counter(
    'sentrix_requests_total',
    'Total requests',
    ['method', 'endpoint', 'status']
)

request_duration = Histogram(
    'sentrix_request_duration_seconds',
    'Request duration in seconds',
    ['method', 'endpoint']
)

# Database metrics
db_query_duration = Histogram(
    'sentrix_db_query_duration_seconds',
    'Database query duration in seconds',
    ['query_type', 'table']
)

db_connections = Gauge(
    'sentrix_db_connections',
    'Number of database connections',
    ['status']  # active, idle
)

# Authentication metrics
login_attempts = Counter(
    'sentrix_login_attempts_total',
    'Total login attempts',
    ['status']  # success, failed
)

token_refreshes = Counter(
    'sentrix_token_refreshes_total',
    'Total token refreshes'
)

# API analysis metrics
analysis_tasks = Counter(
    'sentrix_analysis_tasks_total',
    'Total analysis tasks',
    ['type', 'status']  # type: influencer, company, etc | status: success, failed
)

analysis_duration = Histogram(
    'sentrix_analysis_duration_seconds',
    'Analysis duration in seconds',
    ['type']
)

# Error metrics
errors_total = Counter(
    'sentrix_errors_total',
    'Total errors',
    ['error_type', 'endpoint']
)

# Rate limit metrics
rate_limit_hits = Counter(
    'sentrix_rate_limit_hits_total',
    'Total rate limit hits',
    ['endpoint', 'ip_address']
)

# Cache metrics
cache_hits = Counter(
    'sentrix_cache_hits_total',
    'Total cache hits',
    ['cache_type']
)

cache_misses = Counter(
    'sentrix_cache_misses_total',
    'Total cache misses',
    ['cache_type']
)

# Background job metrics
background_jobs_running = Gauge(
    'sentrix_background_jobs_running',
    'Number of running background jobs',
    ['job_type']
)

background_jobs_total = Counter(
    'sentrix_background_jobs_total',
    'Total background jobs executed',
    ['job_type', 'status']  # status: success, failed
)


# ============================================================================
# METRICS FUNCTIONS
# ============================================================================

def record_request(method: str, endpoint: str, status_code: int, duration: float):
    """Record HTTP request metrics"""
    request_count.labels(
        method=method,
        endpoint=endpoint,
        status=status_code
    ).inc()
    
    request_duration.labels(
        method=method,
        endpoint=endpoint
    ).observe(duration)


def record_db_query(query_type: str, table: str, duration: float):
    """Record database query metrics"""
    db_query_duration.labels(
        query_type=query_type,
        table=table
    ).observe(duration)


def record_login_attempt(success: bool):
    """Record login attempt"""
    login_attempts.labels(
        status="success" if success else "failed"
    ).inc()


def record_analysis(analysis_type: str, success: bool, duration: float):
    """Record analysis task"""
    analysis_tasks.labels(
        type=analysis_type,
        status="success" if success else "failed"
    ).inc()
    
    analysis_duration.labels(
        type=analysis_type
    ).observe(duration)


def record_error(error_type: str, endpoint: str):
    """Record error"""
    errors_total.labels(
        error_type=error_type,
        endpoint=endpoint
    ).inc()


def record_rate_limit_hit(endpoint: str, ip_address: str):
    """Record rate limit hit"""
    rate_limit_hits.labels(
        endpoint=endpoint,
        ip_address=ip_address
    ).inc()


def record_cache_hit(cache_type: str):
    """Record cache hit"""
    cache_hits.labels(
        cache_type=cache_type
    ).inc()


def record_cache_miss(cache_type: str):
    """Record cache miss"""
    cache_misses.labels(
        cache_type=cache_type
    ).inc()


def set_db_connections(active: int, idle: int):
    """Set database connection count"""
    db_connections.labels(status="active").set(active)
    db_connections.labels(status="idle").set(idle)


def update_background_jobs(job_type: str, running: int):
    """Update background jobs count"""
    background_jobs_running.labels(
        job_type=job_type
    ).set(running)


def record_background_job(job_type: str, success: bool):
    """Record background job execution"""
    background_jobs_total.labels(
        job_type=job_type,
        status="success" if success else "failed"
    ).inc()


# ============================================================================
# PROMETHEUS ENDPOINT
# ============================================================================

def get_metrics():
    """Get Prometheus metrics in text format"""
    return generate_latest(REGISTRY).decode('utf-8')


# ============================================================================
# METRICS MIDDLEWARE
# ============================================================================

def create_metrics_middleware():
    """Create middleware for automatic metrics recording"""
    async def middleware(request, call_next):
        start_time = time.time()
        
        try:
            response = await call_next(request)
        except Exception as exc:
            # Record error
            record_error(
                error_type=type(exc).__name__,
                endpoint=request.url.path
            )
            raise
        
        # Record request metrics
        duration = time.time() - start_time
        record_request(
            method=request.method,
            endpoint=request.url.path,
            status_code=response.status_code,
            duration=duration
        )
        
        return response
    
    return middleware


# ============================================================================
# HEALTH CHECK
# ============================================================================

class HealthStatus:
    """Application health status"""
    
    def __init__(self):
        self.db_connected = False
        self.cache_available = False
        self.last_check = datetime.utcnow()
        self.error_rate = 0.0
    
    def to_dict(self):
        return {
            "status": "healthy" if self.is_healthy() else "unhealthy",
            "timestamp": self.last_check.isoformat(),
            "components": {
                "database": "connected" if self.db_connected else "disconnected",
                "cache": "available" if self.cache_available else "unavailable",
            },
            "error_rate": f"{self.error_rate:.2%}"
        }
    
    def is_healthy(self):
        """Check if system is healthy"""
        return self.db_connected and self.cache_available and self.error_rate < 0.05


# Global health status
health_status = HealthStatus()


def get_health_status():
    """Get current health status"""
    return health_status.to_dict()
