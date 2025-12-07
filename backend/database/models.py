"""
Database Models - SQLAlchemy ORM
Estrutura para armazenar análises no PostgreSQL/Supabase
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import Column, String, Integer, Float, DateTime, Text, JSON, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
import uuid

Base = declarative_base()


class Influencer(Base):
    """Influencer Profile Storage"""
    __tablename__ = "influencers"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String(255), unique=True, nullable=False, index=True)
    followers = Column(Integer, nullable=True)
    following = Column(Integer, nullable=True)
    is_verified = Column(Boolean, default=False)
    bio = Column(Text, nullable=True)
    profile_pic_url = Column(String(500), nullable=True)
    
    # Instagram Integration (FASE 1 Real Data)
    instagram_id = Column(String(100), unique=True, nullable=True, index=True)
    website = Column(String(500), nullable=True)
    business_category = Column(String(100), nullable=True)
    
    # Sync tracking
    last_synced = Column(DateTime, nullable=True)
    sync_status = Column(String(20), default="pending")  # pending, syncing, success, failed
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_analyzed = Column(DateTime, nullable=True)
    
    # Relationships
    analyses = relationship("InfluencerAnalysis", back_populates="influencer", cascade="all, delete-orphan")
    posts = relationship("Post", back_populates="influencer", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Influencer {self.username}>"


class InfluencerAnalysis(Base):
    """Analysis Results Storage"""
    __tablename__ = "influencer_analyses"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    influencer_id = Column(String, ForeignKey("influencers.id"), nullable=False, index=True)
    
    # Analysis Results
    total_posts_analyzed = Column(Integer, default=0)
    total_comments_analyzed = Column(Integer, default=0)
    
    # Sentiment
    positive_count = Column(Integer, default=0)
    negative_count = Column(Integer, default=0)
    neutral_count = Column(Integer, default=0)
    average_sentiment_score = Column(Float, default=0.0)
    sentiment_trend = Column(String(50))  # RISING, FALLING, STABLE
    
    # Semantic
    top_brands = Column(JSON, default=dict)
    top_products = Column(JSON, default=dict)
    top_topics = Column(JSON, default=list)
    top_keywords = Column(JSON, default=list)
    
    # RDF & RAG
    rdf_ontology_path = Column(String(500), nullable=True)
    rag_index_path = Column(String(500), nullable=True)
    rdf_triple_count = Column(Integer, default=0)
    rag_document_count = Column(Integer, default=0)
    
    # Metadata
    processing_time_seconds = Column(Float, default=0.0)
    data_source = Column(String(50), default="simulated")  # "instagram_real" ou "simulated"
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    influencer = relationship("Influencer", back_populates="analyses")
    
    def __repr__(self):
        return f"<AnalysisResult {self.id}>"


class Post(Base):
    """Instagram Post Storage"""
    __tablename__ = "posts"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    influencer_id = Column(String, ForeignKey("influencers.id"), nullable=False, index=True)
    post_id = Column(String(255), nullable=False)
    caption = Column(Text, nullable=True)
    likes_count = Column(Integer, default=0)
    comments_count = Column(Integer, default=0)
    views_count = Column(Integer, nullable=True)
    media_type = Column(String(50))  # photo, video, carousel, reels
    media_url = Column(String(500), nullable=True)
    timestamp = Column(DateTime, nullable=True)
    
    # Instagram Integration
    instagram_id = Column(String(100), unique=True, nullable=True, index=True)
    
    # Analysis
    sentiment_score = Column(Float, nullable=True)
    sentiment_label = Column(String(20))  # positive, negative, neutral
    topics = Column(JSON, default=list)
    keywords = Column(JSON, default=list)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    influencer = relationship("Influencer", back_populates="posts")
    comments = relationship("Comment", back_populates="post", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Post {self.post_id}>"


class Comment(Base):
    """Instagram Comment Storage"""
    __tablename__ = "comments"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    post_id = Column(String, ForeignKey("posts.id"), nullable=False, index=True)
    comment_id = Column(String(255), nullable=False)
    text = Column(Text, nullable=False)
    author = Column(String(255), nullable=True)
    likes_count = Column(Integer, default=0)
    timestamp = Column(DateTime, nullable=True)
    
    # Instagram Integration
    instagram_id = Column(String(100), unique=True, nullable=True, index=True)
    author_id = Column(String(100), nullable=True)
    
    # Analysis
    sentiment_score = Column(Float, nullable=True)
    sentiment_label = Column(String(20))  # positive, negative, neutral
    entities = Column(JSON, default=list)
    topics = Column(JSON, default=list)
    keywords = Column(JSON, default=list)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    post = relationship("Post", back_populates="comments")
    
    def __repr__(self):
        return f"<Comment {self.comment_id}>"


class RDFOntology(Base):
    """RDF Ontology Storage"""
    __tablename__ = "rdf_ontologies"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    analysis_id = Column(String, ForeignKey("influencer_analyses.id"), nullable=False, unique=True)
    
    # RDF Data
    triple_count = Column(Integer, default=0)
    class_count = Column(Integer, default=0)
    property_count = Column(Integer, default=0)
    
    # File Paths
    turtle_path = Column(String(500), nullable=True)
    xml_path = Column(String(500), nullable=True)
    jsonld_path = Column(String(500), nullable=True)
    
    # Raw RDF (optional - for small graphs)
    rdf_content = Column(Text, nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<RDFOntology {self.id}>"


class RAGIndex(Base):
    """RAG Index Storage"""
    __tablename__ = "rag_indexes"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    analysis_id = Column(String, ForeignKey("influencer_analyses.id"), nullable=False, unique=True)
    
    # Index Info
    document_count = Column(Integer, default=0)
    indexed_at = Column(DateTime, default=datetime.utcnow)
    
    # Storage
    index_path = Column(String(500), nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<RAGIndex {self.id}>"


class AnalysisQuery(Base):
    """Store User Queries for RAG"""
    __tablename__ = "analysis_queries"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    analysis_id = Column(String, ForeignKey("influencer_analyses.id"), nullable=False)
    
    # Query
    query_text = Column(Text, nullable=False)
    query_type = Column(String(50))  # "sentiment", "brand", "topic", "general"
    
    # Response
    response_text = Column(Text, nullable=True)
    context_documents = Column(JSON, default=list)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    processing_time_ms = Column(Integer, default=0)
    
    def __repr__(self):
        return f"<Query {self.id}>"


# ============================================================
# NOVOS MODELOS PARA EMPRESAS E MATCHING
# ============================================================

class Company(Base):
    """Empresa parceira que busca influenciadores"""
    __tablename__ = "companies"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False, unique=True, index=True)
    website = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    niches = Column(JSON, default=list)  # Ex: ['moda', 'sustentabilidade']
    
    # Critérios de busca
    ideal_follower_min = Column(Integer, default=1000)
    ideal_follower_max = Column(Integer, default=1000000)
    preferred_sentiment_min = Column(Float, default=0.6)  # Mínimo 60% positivo
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    matches = relationship("InfluencerCompanyMatch", back_populates="company", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Company {self.name}>"


class InfluencerCompanyMatch(Base):
    """Match entre influenciador e campanha da empresa"""
    __tablename__ = "influencer_company_matches"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    influencer_id = Column(String, ForeignKey("influencers.id"), nullable=False, index=True)
    company_id = Column(String, ForeignKey("companies.id"), nullable=False, index=True)
    
    # Scores
    semantic_match_score = Column(Float, default=0.0)  # 0-1: similaridade em tópicos
    sentiment_score = Column(Float, default=0.0)  # 0-1: qualidade de sentimento
    engagement_score = Column(Float, default=0.0)  # 0-1: nível de engajamento
    overall_match_score = Column(Float, default=0.0)  # média ponderada
    
    # Status
    status = Column(String(50), default="suggested")  # suggested, approved, rejected, active
    match_reason = Column(Text, nullable=True)  # Descrição do match
    suggested_improvements = Column(JSON, default=list)  # Sugestões de melhorias
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    influencer = relationship("Influencer", backref="matches")
    company = relationship("Company", back_populates="matches")
    
    def __repr__(self):
        return f"<Match {self.influencer_id} ↔ {self.company_id}>"


class AnalysisHistory(Base):
    """Histórico de análises para rastrear evolução"""
    __tablename__ = "analysis_history"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    analysis_id = Column(String, ForeignKey("influencer_analyses.id"), nullable=False, index=True)
    
    # Métrica rastreada
    metric_name = Column(String(100), nullable=False)  # 'sentiment_score', 'topic_distribution', etc
    metric_value = Column(JSON, nullable=False)  # Valor da métrica
    
    # Timestamp
    recorded_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    analysis = relationship("InfluencerAnalysis", backref="history")
    
    def __repr__(self):
        return f"<History {self.analysis_id} - {self.metric_name}>"


class RecommendationFeedback(Base):
    """Feedback dos usuários sobre recomendações"""
    __tablename__ = "recommendation_feedback"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    match_id = Column(String, ForeignKey("influencer_company_matches.id"), nullable=False, index=True)
    
    # Feedback
    feedback_type = Column(String(50))  # 'match_useful', 'suggestion_helpful', 'issue'
    rating = Column(Integer, nullable=True)  # 1-5 stars
    comment = Column(Text, nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    match = relationship("InfluencerCompanyMatch", backref="feedbacks")
    
    def __repr__(self):
        return f"<Feedback {self.match_id}>"


# ============================================================================
# USER AUTHENTICATION MODELS (FASE 1)
# ============================================================================

class User(Base):
    """User Account Storage"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    
    # User Profile
    full_name = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
    
    # Relationships
    api_keys = relationship("APIKey", back_populates="user", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="user", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<User {self.username}>"


class APIKey(Base):
    """API Keys for user authentication"""
    __tablename__ = "api_keys"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    key = Column(String(255), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    last_used_at = Column(DateTime, nullable=True)
    expires_at = Column(DateTime, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="api_keys")
    
    def __repr__(self):
        return f"<APIKey {self.name}>"


class AuditLog(Base):
    """Audit trail for security events"""
    __tablename__ = "audit_logs"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    
    action = Column(String(100), nullable=False)  # login, logout, api_call, etc
    resource = Column(String(255), nullable=True)  # what was accessed
    details = Column(JSON, nullable=True)  # additional details
    
    ip_address = Column(String(45), nullable=True)  # supports IPv6
    user_agent = Column(String(500), nullable=True)
    
    status = Column(String(20), default="success")  # success, failed
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    user = relationship("User", back_populates="audit_logs")
    
    def __repr__(self):
        return f"<AuditLog {self.action}>"
