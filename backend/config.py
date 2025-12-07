"""
SENTRIX Backend - Architecture & Configuration
FastAPI + Supabase + PostgreSQL
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application Settings"""
    
    # App
    APP_NAME: str = "SENTRIX Backend"
    APP_VERSION: str = "2.0.0"
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # API
    API_PORT: int = int(os.getenv("API_PORT", "8000"))
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PREFIX: str = "/api/v1"
    API_RELOAD: bool = os.getenv("API_RELOAD", "true").lower() == "true"
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # Database
    SUPABASE_URL: str = os.getenv("SUPABASE_URL", "")
    SUPABASE_KEY: str = os.getenv("SUPABASE_KEY", "")
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://localhost/sentrix")
    
    # Instagram
    INSTAGRAM_USERNAME: Optional[str] = os.getenv("INSTAGRAM_USERNAME")
    INSTAGRAM_PASSWORD: Optional[str] = os.getenv("INSTAGRAM_PASSWORD")
    INSTAGRAM_PROXY: Optional[str] = os.getenv("INSTAGRAM_PROXY")
    INSTAGRAM_CACHE_TTL: int = 3600
    
    # RAG
    RAG_TOP_K: int = int(os.getenv("RAG_TOP_K", "5"))
    RAG_MIN_RELEVANCE_SCORE: float = float(os.getenv("RAG_MIN_RELEVANCE_SCORE", "0.3"))
    RAG_CHUNK_SIZE: int = int(os.getenv("RAG_CHUNK_SIZE", "512"))
    RAG_OVERLAP: int = int(os.getenv("RAG_OVERLAP", "50"))
    
    # RDF
    RDF_STORAGE_PATH: str = os.getenv("RDF_STORAGE_PATH", "./data/rdf")
    RDF_NAMESPACE: str = os.getenv("RDF_NAMESPACE", "http://sentrix.ai/ontology/")
    RDF_FORMAT: str = "turtle"
    
    # Google Gemini AI
    GEMINI_API_KEY: Optional[str] = os.getenv("GEMINI_API_KEY")
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_HOURS: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_HOURS", "24"))
    
    # CORS
    ALLOWED_ORIGINS: str = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:8000")
    
    # Paths
    DATA_DIR: str = os.getenv("DATA_DIR", "./data")
    MODELS_CACHE_DIR: str = os.getenv("MODELS_CACHE_DIR", "./models_cache")
    LOGS_DIR: str = os.getenv("LOGS_DIR", "./logs")
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "allow"  # Allow extra fields from .env


settings = Settings()
