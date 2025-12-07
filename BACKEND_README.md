# 🚀 SENTRIX Backend - Setup Guide

Enterprise-grade Influencer Analysis Backend with RAG + RDF + Sentiment Analysis

## 📋 Table of Contents

- [Features](#features)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Database Setup](#database-setup)
- [Running the API](#running-the-api)
- [API Documentation](#api-documentation)
- [Testing](#testing)
- [Project Structure](#project-structure)

## ✨ Features

- **Advanced Analysis**: RAG (Retrieval-Augmented Generation) + RDF (Resource Description Framework) + Sentiment Analysis
- **Real Instagram Data**: Direct Instagram integration with automatic fallback to realistic simulated data
- **Persistent Storage**: PostgreSQL database for all analysis results
- **RESTful API**: FastAPI with automatic OpenAPI documentation
- **Semantic Web**: RDF/OWL ontology generation and SPARQL-ready graphs
- **Vector Search**: RAG indexing for intelligent query responses
- **Authentication**: JWT-based token authentication
- **Production Ready**: CORS, error handling, logging, and monitoring

## 🔧 Prerequisites

- Python 3.10+
- PostgreSQL 12+ (or use Docker)
- pip or conda

## 📦 Installation

### 1. Clone and Setup Virtual Environment

```bash
cd /home/lucasbastos/sentrix

# Create virtual environment
python -m venv venv

# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment Variables

```bash
# Copy example to .env
cp .env.example .env

# Edit .env with your settings
# Important fields:
# - DATABASE_URL: PostgreSQL connection string
# - INSTAGRAM_USERNAME/PASSWORD: For real Instagram data (optional)
# - SECRET_KEY: Generate a secure key for JWT
```

## 🗄️ Database Setup

### Option 1: PostgreSQL with Docker (Recommended)

```bash
# Start PostgreSQL and Redis containers
docker-compose up -d

# Verify containers are running
docker-compose ps

# Expected output:
# sentrix-db     postgres:16-alpine
# sentrix-cache  redis:7-alpine
```

### Option 2: Local PostgreSQL Installation

```bash
# Create database
createdb -U postgres sentrix_db

# Update DATABASE_URL in .env:
DATABASE_URL=postgresql://postgres:password@localhost:5432/sentrix_db
```

### 3. Initialize Database Tables

The database tables are created automatically on API startup through SQLAlchemy.

Verify tables were created:

```bash
psql -U sentrix -d sentrix_db -c "\dt"
```

Expected tables:
- `influencer`
- `influencer_analysis`
- `post`
- `comment`
- `rdf_ontology`
- `rag_index`
- `analysis_query`

## 🚀 Running the API

### Start the FastAPI Server

```bash
# From the project root with venv activated
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### Expected Output

```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

### Verify Server is Running

```bash
# In another terminal
curl http://localhost:8000/

# Response:
# {"status":"running","service":"SENTRIX Backend API","version":"1.0.0"}
```

## 📖 API Documentation

Once the server is running, access:

- **Interactive Docs (Swagger UI)**: http://localhost:8000/docs
- **Alternative Docs (ReDoc)**: http://localhost:8000/redoc
- **OpenAPI Schema**: http://localhost:8000/openapi.json

## 🧪 Testing

### Run Full API Test Suite

```bash
# In a new terminal (keep API running)
python test_api.py
```

The test suite will:
1. Test health endpoint
2. Start an influencer analysis
3. Retrieve analysis results
4. Get sentiment statistics
5. Get semantic statistics
6. Execute RAG query
7. Export RDF ontology
8. List influencers

### Individual API Calls

```bash
# Health check
curl http://localhost:8000/api/v1/health

# List analyses
curl http://localhost:8000/api/v1/analyses

# Analyze influencer
curl -X POST http://localhost:8000/api/v1/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "username": "natgeo",
    "posts_limit": 5,
    "comments_per_post": 10,
    "data_source": "auto"
  }'

# Get specific analysis
curl http://localhost:8000/api/v1/analyses/{analysis_id}

# Sentiment statistics
curl http://localhost:8000/api/v1/statistics/sentiment/{analysis_id}

# Semantic statistics
curl http://localhost:8000/api/v1/statistics/semantic/{analysis_id}

# RAG query
curl -X POST http://localhost:8000/api/v1/query \
  -H "Content-Type: application/json" \
  -d '{
    "analysis_id": "{analysis_id}",
    "query": "What are the main topics?",
    "top_k": 5
  }'

# Export RDF
curl -X POST http://localhost:8000/api/v1/export-rdf \
  -H "Content-Type: application/json" \
  -d '{
    "analysis_id": "{analysis_id}",
    "format": "turtle"
  }'
```

## 📁 Project Structure

```
sentrix/
├── backend/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application
│   ├── config.py               # Settings and configuration
│   ├── auth.py                 # JWT authentication
│   ├── database/
│   │   ├── models.py           # SQLAlchemy ORM models
│   │   └── database.py         # Session management
│   ├── routes/
│   │   ├── __init__.py
│   │   └── analysis.py         # Analysis API endpoints
│   ├── schemas.py              # Pydantic request/response models
│   └── services/
│       └── analysis_service.py # Business logic orchestration
├── src/
│   ├── sentiment_analyzer.py   # NLP sentiment analysis
│   ├── semantic_analyzer.py    # Semantic analysis
│   ├── semantic_web.py         # RDF/OWL generation
│   ├── rag_pipeline.py         # RAG indexing and retrieval
│   ├── real_instagram_scraper_v2.py  # Data collection
│   └── ...
├── requirements.txt            # Python dependencies
├── docker-compose.yml          # PostgreSQL + Redis
├── .env.example               # Environment variables template
├── test_api.py                # API test suite
└── README.md                  # This file
```

## 🔐 Security

### Production Checklist

- [ ] Change `SECRET_KEY` in `.env` to a secure random value
- [ ] Set `ENVIRONMENT=production`
- [ ] Use strong database password
- [ ] Configure `ALLOWED_ORIGINS` for CORS
- [ ] Use HTTPS/SSL in production
- [ ] Set up proper logging and monitoring
- [ ] Configure rate limiting
- [ ] Regular security updates

### Generate Secure Secret Key

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

## 📊 API Endpoints Summary

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/health` | Health check |
| POST | `/api/v1/analyze` | Start analysis |
| GET | `/api/v1/analyses` | List analyses |
| GET | `/api/v1/analyses/{id}` | Get analysis details |
| POST | `/api/v1/query` | RAG query |
| POST | `/api/v1/export-rdf` | Export RDF |
| GET | `/api/v1/influencers` | List influencers |
| GET | `/api/v1/influencers/{id}` | Get influencer |
| GET | `/api/v1/statistics/sentiment/{id}` | Sentiment stats |
| GET | `/api/v1/statistics/semantic/{id}` | Semantic stats |

## 🐛 Troubleshooting

### Database Connection Error

```
sqlalchemy.exc.OperationalError: could not connect to server
```

Solution:
1. Verify PostgreSQL is running: `docker-compose ps`
2. Check DATABASE_URL in `.env`
3. Verify credentials and database name

### Import Errors

```
ModuleNotFoundError: No module named 'backend'
```

Solution:
1. Ensure you're in the project root directory
2. Verify venv is activated
3. Run: `pip install -e .`

### Port Already in Use

```
OSError: [Errno 48] Address already in use
```

Solution:
```bash
# Find process using port 8000
lsof -i :8000

# Kill process
kill -9 <PID>

# Or use different port:
python -m uvicorn backend.main:app --port 8001
```

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org)
- [PostgreSQL Documentation](https://www.postgresql.org/docs)
- [RDFlib Documentation](https://rdflib.readthedocs.io)

## 🤝 Support

For issues or questions:
1. Check this README
2. Review API documentation at `/docs`
3. Check logs in `./logs` directory
4. Review database tables with `psql`

## 📝 License

This project is part of the SENTRIX system.

---

**Happy analyzing! 🎯**
