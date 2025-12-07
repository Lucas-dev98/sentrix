"""
Analysis Service - Orchestrates all analysis operations
"""

from typing import Dict, Optional
from datetime import datetime
import time
import json
from sqlalchemy.orm import Session

from backend.database.models import (
    Influencer, InfluencerAnalysis, Post, Comment,
    RDFOntology, RAGIndex, AnalysisQuery
)
from backend.schemas import AnalysisResponse, SentimentDistribution

# Import from main SENTRIX modules
import sys
sys.path.insert(0, '/home/lucasbastos/sentrix')

from src.real_instagram_scraper_v2 import RealInstagramScraperV2
from src.influencer_analyzer import InfluencerAnalyzer
from src.semantic_web import SemanticWebBuilder
from src.rag_pipeline import RAGPipeline


class AnalysisService:
    """Orchestrates complete analysis workflow"""
    
    def __init__(self, db: Session):
        self.db = db
        self.analyzer = InfluencerAnalyzer()
        self.web_builder = SemanticWebBuilder()
        self.rag_pipeline = RAGPipeline()
    
    def analyze_influencer(
        self,
        username: str,
        posts_limit: int = 5,
        comments_per_post: int = 20,
        data_source: str = "auto"
    ) -> Dict:
        """
        Complete analysis workflow:
        1. Collect data
        2. Analyze sentiment & semantic
        3. Generate RDF ontology
        4. Index for RAG
        5. Store in database
        """
        
        start_time = time.time()
        
        # 1. Get or create influencer record
        influencer = self.db.query(Influencer).filter_by(username=username).first()
        if not influencer:
            influencer = Influencer(username=username)
            self.db.add(influencer)
            self.db.commit()
        
        print(f"📊 Analyzing @{username}...")
        
        # 2. Collect data
        if data_source == "auto" or data_source == "simulated":
            scraper = RealInstagramScraperV2()
            profile_data = scraper.get_full_profile_data(
                username, 
                posts_limit=posts_limit,
                comments_per_post=comments_per_post
            )
        else:
            raise ValueError(f"Unknown data source: {data_source}")
        
        # 3. Analyze
        analysis_result = self.analyzer.analyze_influencer(
            username,
            posts_limit=posts_limit,
            comments_per_post=comments_per_post
        )
        
        if not analysis_result:
            raise ValueError(f"Analysis returned None for @{username}")
        
        # 4. Create analysis record
        db_analysis = InfluencerAnalysis(
            influencer_id=influencer.id,
            total_posts_analyzed=analysis_result.total_posts_analyzed,
            total_comments_analyzed=analysis_result.total_comments_analyzed,
            positive_count=analysis_result.sentiment_distribution.positive_count,
            negative_count=analysis_result.sentiment_distribution.negative_count,
            neutral_count=analysis_result.sentiment_distribution.neutral_count,
            average_sentiment_score=analysis_result.average_sentiment_score,
            sentiment_trend=analysis_result.sentiment_trend.direction.value,
            top_brands=analysis_result.top_brands,
            top_products=analysis_result.top_products,
            top_topics=[t.name for t in analysis_result.top_topics],
            top_keywords=[k.word for k in analysis_result.top_keywords],
            data_source="simulated" if data_source == "simulated" else "instagram_real"
        )
        self.db.add(db_analysis)
        self.db.flush()
        
        # 5. Generate RDF
        print("🔗 Generating RDF ontology...")
        ontology = self.web_builder.build_from_analysis(analysis_result)
        
        # Save RDF files
        rdf_dir = f"./data/rdf/{db_analysis.id}"
        os.makedirs(rdf_dir, exist_ok=True)
        
        turtle_path = f"{rdf_dir}/ontology.ttl"
        ontology.export_rdf(format="turtle", filename=turtle_path)
        
        db_rdf = RDFOntology(
            analysis_id=db_analysis.id,
            triple_count=len(ontology.g),
            turtle_path=turtle_path
        )
        self.db.add(db_rdf)
        
        db_analysis.rdf_ontology_path = turtle_path
        db_analysis.rdf_triple_count = len(ontology.g)
        
        # 6. Index for RAG
        print("📑 Indexing for RAG...")
        self.rag_pipeline.index_analysis_result(analysis_result)
        
        rag_dir = f"./data/rag/{db_analysis.id}"
        os.makedirs(rag_dir, exist_ok=True)
        rag_path = f"{rag_dir}/index.json"
        self.rag_pipeline.vector_store.export_index(rag_path)
        
        db_rag = RAGIndex(
            analysis_id=db_analysis.id,
            document_count=len(self.rag_pipeline.vector_store.documents),
            index_path=rag_path
        )
        self.db.add(db_rag)
        
        db_analysis.rag_index_path = rag_path
        db_analysis.rag_document_count = len(self.rag_pipeline.vector_store.documents)
        
        # 7. Store posts and comments
        self._store_posts_and_comments(db_analysis, analysis_result)
        
        # 8. Calculate processing time
        processing_time = time.time() - start_time
        db_analysis.processing_time_seconds = processing_time
        influencer.last_analyzed = datetime.utcnow()
        
        # Commit all changes
        self.db.commit()
        
        print(f"✅ Analysis complete in {processing_time:.2f}s")
        
        return {
            "analysis_id": db_analysis.id,
            "influencer_id": influencer.id,
            "processing_time": processing_time,
            "rdf_triples": db_analysis.rdf_triple_count,
            "rag_documents": db_analysis.rag_document_count
        }
    
    def _store_posts_and_comments(self, analysis: InfluencerAnalysis, result):
        """Store posts and comments in database"""
        for processed_comment in result.processed_comments:
            # Get or create post
            post = self.db.query(Post).filter_by(
                influencer_id=analysis.influencer_id,
                post_id=processed_comment.source_post_id
            ).first()
            
            if not post:
                post = Post(
                    influencer_id=analysis.influencer_id,
                    post_id=processed_comment.source_post_id,
                )
                self.db.add(post)
                self.db.flush()
            
            # Create comment
            comment = Comment(
                post_id=post.id,
                comment_id=f"{processed_comment.source_post_id}_{processed_comment.comment_id}",
                text=processed_comment.text,
                author=processed_comment.comment_id,  # Use comment_id as author placeholder
                sentiment_score=processed_comment.sentiment.sentiment.score,
                sentiment_label=processed_comment.sentiment.sentiment.label,
                entities=[e.text for e in processed_comment.semantic.entities],
                topics=[t.name for t in processed_comment.semantic.topics],
                keywords=[k.word for k in processed_comment.semantic.keywords]
            )
            self.db.add(comment)
    
    def query_analysis(self, analysis_id: str, query: str, top_k: int = 5) -> Dict:
        """Query analysis with RAG"""
        
        start_time = time.time()
        
        # Get analysis
        analysis = self.db.query(InfluencerAnalysis).filter_by(id=analysis_id).first()
        if not analysis:
            raise ValueError(f"Analysis not found: {analysis_id}")
        
        # Load RAG index
        with open(analysis.rag_index_path, 'r') as f:
            index_data = json.load(f)
        
        # Reload RAG pipeline with index
        self.rag_pipeline.vector_store.documents = [
            self.rag_pipeline.vector_store.Document(**doc) 
            for doc in index_data.get('documents', [])
        ]
        
        # Query
        response = self.rag_pipeline.query_influencer(
            analysis.influencer.username,
            query
        )
        
        processing_time = time.time() - start_time
        
        # Store query
        db_query = AnalysisQuery(
            analysis_id=analysis_id,
            query_text=query,
            response_text=response['insights'],
            context_documents=response['context_documents'],
            processing_time_ms=int(processing_time * 1000)
        )
        self.db.add(db_query)
        self.db.commit()
        
        return {
            "query_id": db_query.id,
            "query": query,
            "response": response['insights'],
            "context_documents": response['context_documents'],
            "processing_time_ms": int(processing_time * 1000)
        }


import os
