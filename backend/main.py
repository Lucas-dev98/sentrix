"""
SENTRIX Backend - FastAPI Application
Enterprise-grade API for Influencer Analysis with RAG + RDF + Sentiment
"""

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.openapi.utils import get_openapi
import logging
import time
from datetime import datetime

from backend.config import settings
from backend.database.database import init_db, engine
from backend.database.models import Base
from backend.routes.analysis import router as analysis_router
from backend.routes.companies import router as companies_router
from backend.routes.campaigns import router as campaigns_router
from backend.routes.auth import router as auth_router
from backend.routes.instagram_sync import router as instagram_sync_router
from backend.routes.instagram_public import router as instagram_public_router
from backend.routes.instagram_scraping import router as instagram_scraping_router
from backend.routes.instagram_posts_comments import router as instagram_posts_comments_router
from backend.rate_limiter import limiter, setup_rate_limiting
from backend.monitoring import get_metrics, get_health_status

# === Logging Configuration ===
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# === FastAPI App ===
app = FastAPI(
    title="SENTRIX Backend API",
    description="Advanced Influencer Analysis System with RAG, RDF, and Sentiment Analysis",
    version=settings.APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# === Setup Rate Limiting ===
setup_rate_limiting(app)

# === CORS Middleware ===
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# === Custom Middleware ===

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Add processing time to response headers"""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all requests"""
    logger.info(f"{request.method} {request.url.path}")
    response = await call_next(request)
    logger.info(f"Status: {response.status_code}")
    return response


# === Exception Handlers ===

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status": "error",
            "detail": exc.detail,
            "timestamp": datetime.utcnow().isoformat()
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    logger.error(f"Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "detail": "Internal server error",
            "timestamp": datetime.utcnow().isoformat()
        }
    )


# === Database Initialization ===

@app.on_event("startup")
async def startup():
    """Initialize database on startup"""
    logger.info("Starting SENTRIX Backend API...")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    logger.info(f"Database: {settings.DATABASE_URL}")
    
    try:
        # Create database tables
        init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {str(e)}")
        raise


@app.on_event("shutdown")
async def shutdown():
    """Cleanup on shutdown"""
    logger.info("Shutting down SENTRIX Backend API...")


# === Route Registration ===

# Include routers
app.include_router(auth_router)
app.include_router(analysis_router)
app.include_router(companies_router)
app.include_router(campaigns_router)
app.include_router(instagram_sync_router)
app.include_router(instagram_public_router)
app.include_router(instagram_scraping_router)
app.include_router(instagram_posts_comments_router)

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "status": "running",
        "service": "SENTRIX Backend API",
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "timestamp": datetime.utcnow().isoformat()
    }


@app.get("/api/health")
async def health():
    """Health check endpoint"""
    return get_health_status()


@app.get("/api/metrics")
async def metrics():
    """Prometheus metrics endpoint"""
    return {
        "metrics": get_metrics()
    }


# === OpenAPI Customization ===

def custom_openapi():
    """Customize OpenAPI schema"""
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title="SENTRIX Backend API",
        version=settings.APP_VERSION,
        description="Advanced Influencer Analysis System with RAG, RDF, and Sentiment Analysis",
        routes=app.routes,
    )
    
    openapi_schema["info"]["x-logo"] = {
        "url": "https://fastapi.tiangolo.com/img/logo-margin/logo-teal.png"
    }
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "backend.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.ENVIRONMENT == "development",
        log_level=settings.LOG_LEVEL.lower()
    )
