"""
Unit Tests for SENTRIX Backend
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.main import app
from backend.database.models import Base
from backend.database.database import get_db_session
from backend.config import settings

# Setup test database
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)


def override_get_db():
    """Override database dependency for testing"""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db_session] = override_get_db
client = TestClient(app)


# ===== Test Classes =====

class TestHealth:
    """Health endpoint tests"""
    
    def test_health_check(self):
        """Test health endpoint returns 200"""
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
    
    def test_root_endpoint(self):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "running"


class TestAnalysis:
    """Analysis endpoint tests"""
    
    def test_list_analyses_empty(self):
        """Test listing analyses when empty"""
        response = client.get("/api/v1/analyses")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 0
    
    def test_analyze_influencer_request_validation(self):
        """Test analysis request validation"""
        # Missing required fields
        response = client.post("/api/v1/analyze", json={})
        assert response.status_code == 422  # Validation error
    
    def test_analyze_influencer_invalid_username(self):
        """Test analysis with invalid username"""
        response = client.post("/api/v1/analyze", json={
            "username": "",
            "posts_limit": 5,
            "comments_per_post": 10,
            "data_source": "auto"
        })
        assert response.status_code == 422


class TestInfluencers:
    """Influencer endpoint tests"""
    
    def test_list_influencers_empty(self):
        """Test listing influencers when empty"""
        response = client.get("/api/v1/influencers")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 0


class TestRAGQuery:
    """RAG query endpoint tests"""
    
    def test_query_request_validation(self):
        """Test RAG query request validation"""
        # Missing required fields
        response = client.post("/api/v1/query", json={})
        assert response.status_code == 422
    
    def test_query_with_invalid_analysis_id(self):
        """Test query with non-existent analysis"""
        response = client.post("/api/v1/query", json={
            "analysis_id": "invalid-id",
            "query": "What are the main topics?",
            "top_k": 5
        })
        # Should return 400 or 404
        assert response.status_code in [400, 404]


class TestRDFExport:
    """RDF export endpoint tests"""
    
    def test_export_request_validation(self):
        """Test RDF export request validation"""
        response = client.post("/api/v1/export-rdf", json={})
        assert response.status_code == 422
    
    def test_export_with_invalid_analysis_id(self):
        """Test export with non-existent analysis"""
        response = client.post("/api/v1/export-rdf", json={
            "analysis_id": "invalid-id",
            "format": "turtle"
        })
        assert response.status_code in [400, 404]


class TestStatistics:
    """Statistics endpoint tests"""
    
    def test_sentiment_stats_not_found(self):
        """Test sentiment statistics with non-existent analysis"""
        response = client.get("/api/v1/statistics/sentiment/invalid-id")
        assert response.status_code == 404
    
    def test_semantic_stats_not_found(self):
        """Test semantic statistics with non-existent analysis"""
        response = client.get("/api/v1/statistics/semantic/invalid-id")
        assert response.status_code == 404


class TestErrorHandling:
    """Error handling tests"""
    
    def test_invalid_endpoint(self):
        """Test 404 for invalid endpoint"""
        response = client.get("/api/v1/invalid")
        assert response.status_code == 404
    
    def test_invalid_method(self):
        """Test 405 for invalid method"""
        response = client.put("/api/v1/health")
        assert response.status_code == 405


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
