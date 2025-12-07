"""
FastAPI Routes for SENTRIX Backend
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from datetime import datetime
import uuid

from backend.database.database import get_db_session
from backend.database.models import Influencer, InfluencerAnalysis, Post, Comment
from backend.schemas import (
    AnalysisRequest, AnalysisResponse, SentimentDistribution,
    RAGQueryRequest, RAGQueryResponse,
    RDFExportRequest, RDFExportResponse,
    InfluencerResponse, PostResponse, CommentResponse,
    ErrorResponse, HealthResponse
)
from backend.services.analysis_service import AnalysisService
from backend.config import settings

router = APIRouter(tags=["analysis"])


# === Health Check ===

@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        version=settings.APP_VERSION,
        database="connected",
        rag_available=True,
        rdf_available=True,
        timestamp=datetime.utcnow()
    )


# === Analysis Routes ===

@router.post("/analyze", response_model=dict)
async def analyze_influencer(
    request: AnalysisRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db_session)
):
    """
    Analyze an influencer with RAG + RDF + Sentiment
    
    - **username**: Instagram username
    - **posts_limit**: Number of posts to analyze (1-50)
    - **comments_per_post**: Comments per post (1-100)
    - **data_source**: "auto" (tries real, falls back to simulated), "simulated", "real"
    """
    
    try:
        service = AnalysisService(db)
        
        # Run analysis in background
        result = service.analyze_influencer(
            username=request.username,
            posts_limit=request.posts_limit,
            comments_per_post=request.comments_per_post,
            data_source=request.data_source
        )
        
        return {
            "status": "success",
            "data": result,
            "message": f"Analysis for @{request.username} completed"
        }
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/analyses", response_model=list)
async def list_analyses(
    db: Session = Depends(get_db_session),
    skip: int = 0,
    limit: int = 10
):
    """List all analyses"""
    
    analyses = db.query(InfluencerAnalysis).offset(skip).limit(limit).all()
    return [
        {
            "id": a.id,
            "username": a.influencer.username,
            "total_posts_analyzed": a.total_posts_analyzed,
            "total_comments_analyzed": a.total_comments_analyzed,
            "average_sentiment_score": a.average_sentiment_score,
            "sentiment_trend": a.sentiment_trend,
            "created_at": str(a.created_at),
            "rdf_triple_count": a.rdf_triple_count,
            "rag_document_count": a.rag_document_count
        }
        for a in analyses
    ]


@router.get("/analyses/{analysis_id}", response_model=dict)
async def get_analysis(
    analysis_id: str,
    db: Session = Depends(get_db_session)
):
    """Get specific analysis by ID"""
    
    analysis = db.query(InfluencerAnalysis).filter_by(id=analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    sentiment = SentimentDistribution(
        positive_count=analysis.positive_count,
        negative_count=analysis.negative_count,
        neutral_count=analysis.neutral_count,
        total=analysis.total_comments_analyzed
    )
    
    # Convert to dict to avoid serialization issues
    return {
        "id": analysis.id,
        "username": analysis.influencer.username,
        "total_posts_analyzed": analysis.total_posts_analyzed,
        "total_comments_analyzed": analysis.total_comments_analyzed,
        "positive_count": analysis.positive_count,
        "negative_count": analysis.negative_count,
        "neutral_count": analysis.neutral_count,
        "sentiment_trend": analysis.sentiment_trend,
        "average_sentiment_score": analysis.average_sentiment_score,
        "top_brands": analysis.top_brands,
        "top_products": analysis.top_products,
        "top_topics": analysis.top_topics,
        "top_keywords": analysis.top_keywords,
        "rdf_triple_count": analysis.rdf_triple_count,
        "rag_document_count": analysis.rag_document_count,
        "data_source": analysis.data_source,
        "processing_time_seconds": analysis.processing_time_seconds,
        "created_at": str(analysis.created_at)
    }


# === Influencer Routes ===

@router.get("/influencers", response_model=list)
async def list_influencers(
    db: Session = Depends(get_db_session),
    skip: int = 0,
    limit: int = 10
):
    """List all influencers"""
    
    influencers = db.query(Influencer).offset(skip).limit(limit).all()
    return influencers


@router.get("/influencers/{influencer_id}", response_model=InfluencerResponse)
async def get_influencer(
    influencer_id: str,
    db: Session = Depends(get_db_session)
):
    """Get specific influencer"""
    
    influencer = db.query(Influencer).filter_by(id=influencer_id).first()
    if not influencer:
        raise HTTPException(status_code=404, detail="Influencer not found")
    
    return influencer


# === RAG Query Routes ===

@router.post("/query", response_model=RAGQueryResponse)
async def query_analysis(
    request: RAGQueryRequest,
    db: Session = Depends(get_db_session)
):
    """
    Query an analysis with RAG
    
    Retrieves relevant context and generates insights based on the query
    """
    
    try:
        service = AnalysisService(db)
        result = service.query_analysis(
            analysis_id=request.analysis_id,
            query=request.query,
            top_k=request.top_k
        )
        
        return RAGQueryResponse(
            query_id=result['query_id'],
            query=result['query'],
            response=result['response'],
            context_documents=result['context_documents'],
            processing_time_ms=result['processing_time_ms'],
            created_at=datetime.utcnow()
        )
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# === RDF Export Routes ===

@router.post("/export-rdf", response_model=RDFExportResponse)
async def export_rdf(
    request: RDFExportRequest,
    db: Session = Depends(get_db_session)
):
    """
    Export analysis as RDF
    
    Formats: turtle, xml, json-ld
    """
    
    analysis = db.query(InfluencerAnalysis).filter_by(id=request.analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    if not analysis.rdf_ontology_path:
        raise HTTPException(status_code=400, detail="RDF ontology not generated for this analysis")
    
    return RDFExportResponse(
        analysis_id=request.analysis_id,
        format=request.format,
        triple_count=analysis.rdf_triple_count,
        file_path=analysis.rdf_ontology_path,
        created_at=analysis.created_at
    )


# === Posts Routes ===

@router.get("/analyses/{analysis_id}/posts", response_model=list)
async def get_analysis_posts(
    analysis_id: str,
    db: Session = Depends(get_db_session),
    skip: int = 0,
    limit: int = 10
):
    """Get posts from an analysis"""
    
    analysis = db.query(InfluencerAnalysis).filter_by(id=analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    posts = db.query(Post).filter_by(
        influencer_id=analysis.influencer_id
    ).offset(skip).limit(limit).all()
    
    return posts


# === Comments Routes ===

@router.get("/posts/{post_id}/comments", response_model=list)
async def get_post_comments(
    post_id: str,
    db: Session = Depends(get_db_session),
    skip: int = 0,
    limit: int = 10
):
    """Get comments from a post"""
    
    post = db.query(Post).filter_by(id=post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    comments = db.query(Comment).filter_by(
        post_id=post_id
    ).offset(skip).limit(limit).all()
    
    return comments


# === Statistics Routes ===

@router.get("/statistics/sentiment/{analysis_id}")
async def sentiment_statistics(
    analysis_id: str,
    db: Session = Depends(get_db_session)
):
    """Get sentiment statistics"""
    
    analysis = db.query(InfluencerAnalysis).filter_by(id=analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    total = analysis.total_comments_analyzed
    
    return {
        "positive": {
            "count": analysis.positive_count,
            "percentage": (analysis.positive_count / total * 100) if total > 0 else 0
        },
        "negative": {
            "count": analysis.negative_count,
            "percentage": (analysis.negative_count / total * 100) if total > 0 else 0
        },
        "neutral": {
            "count": analysis.neutral_count,
            "percentage": (analysis.neutral_count / total * 100) if total > 0 else 0
        },
        "average_score": analysis.average_sentiment_score,
        "trend": analysis.sentiment_trend
    }


@router.get("/statistics/semantic/{analysis_id}")
async def semantic_statistics(
    analysis_id: str,
    db: Session = Depends(get_db_session)
):
    """Get semantic statistics"""
    
    analysis = db.query(InfluencerAnalysis).filter_by(id=analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    return {
        "top_brands": analysis.top_brands,
        "top_products": analysis.top_products,
        "top_topics": analysis.top_topics,
        "top_keywords": analysis.top_keywords
    }
