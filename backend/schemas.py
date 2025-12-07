"""
Pydantic Schemas for API Requests/Responses
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime


# === Influencer Schemas ===

class InfluencerBase(BaseModel):
    username: str
    followers: Optional[int] = None
    following: Optional[int] = None
    is_verified: Optional[bool] = False
    bio: Optional[str] = None


class InfluencerCreate(InfluencerBase):
    pass


class InfluencerResponse(InfluencerBase):
    id: str
    created_at: datetime
    updated_at: datetime
    last_analyzed: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# === Analysis Request/Response ===

class AnalysisRequest(BaseModel):
    username: str
    posts_limit: int = Field(5, ge=1, le=50)
    comments_per_post: int = Field(20, ge=1, le=100)
    data_source: str = Field("auto", description="auto, real, simulated")


class SentimentDistribution(BaseModel):
    positive_count: int
    negative_count: int
    neutral_count: int
    total: int
    
    @property
    def positive_pct(self) -> float:
        return (self.positive_count / self.total * 100) if self.total > 0 else 0
    
    @property
    def negative_pct(self) -> float:
        return (self.negative_count / self.total * 100) if self.total > 0 else 0
    
    @property
    def neutral_pct(self) -> float:
        return (self.neutral_count / self.total * 100) if self.total > 0 else 0


class AnalysisResponse(BaseModel):
    id: str
    influencer: InfluencerResponse
    total_posts_analyzed: int
    total_comments_analyzed: int
    
    # Sentiment
    sentiment: SentimentDistribution
    sentiment_trend: str
    average_sentiment_score: float
    
    # Semantic
    top_brands: Dict[str, int]
    top_products: Dict[str, int]
    top_topics: List[Dict]
    top_keywords: List[Dict]
    
    # Technical
    rdf_triple_count: int
    rag_document_count: int
    data_source: str
    processing_time_seconds: float
    created_at: datetime
    
    class Config:
        from_attributes = True


# === RAG Query ===

class RAGQueryRequest(BaseModel):
    analysis_id: str
    query: str = Field(..., min_length=1, max_length=500)
    top_k: int = Field(5, ge=1, le=20)
    min_relevance: float = Field(0.1, ge=0, le=1)


class RAGQueryResponse(BaseModel):
    query_id: str
    query: str
    response: str
    context_documents: List[Dict]
    processing_time_ms: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# === RDF Export ===

class RDFExportRequest(BaseModel):
    analysis_id: str
    format: str = Field("turtle", description="turtle, xml, json-ld")


class RDFExportResponse(BaseModel):
    analysis_id: str
    format: str
    triple_count: int
    file_path: str
    created_at: datetime


# === Post Schema ===

class PostResponse(BaseModel):
    id: str
    post_id: str
    caption: Optional[str]
    likes: int
    comments_count: int
    media_type: str
    sentiment_label: Optional[str]
    sentiment_score: Optional[float]
    topics: List[str]
    keywords: List[str]
    posted_at: Optional[datetime]
    
    class Config:
        from_attributes = True


# === Comment Schema ===

class CommentResponse(BaseModel):
    id: str
    comment_id: str
    text: str
    author: Optional[str]
    likes: int
    sentiment_label: Optional[str]
    sentiment_score: Optional[float]
    entities: List[str]
    topics: List[str]
    keywords: List[str]
    commented_at: Optional[datetime]
    
    class Config:
        from_attributes = True


# === Error Response ===

class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
    request_id: Optional[str] = None


# === Health Check ===

class HealthResponse(BaseModel):
    status: str
    version: str
    database: str
    rag_available: bool
    rdf_available: bool
    timestamp: datetime
