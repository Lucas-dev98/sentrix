# SENTRIX Backend Architecture

## 📐 System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Application                      │
│                  (backend/main.py)                          │
└────────────────────┬────────────────────────────────────────┘
                     │
        ┌────────────┴────────────┐
        │                         │
┌───────▼──────────┐     ┌────────▼──────────┐
│   Analysis API   │     │  Influencer API   │
│   (routes/)      │     │  (routes/)        │
└───────┬──────────┘     └────────┬──────────┘
        │                         │
        └────────────┬────────────┘
                     │
        ┌────────────▼────────────┐
        │  AnalysisService        │
        │  (services/)            │
        └────────────┬────────────┘
                     │
    ┌────────────────┼────────────────┐
    │                │                │
┌───▼────┐     ┌─────▼────┐     ┌────▼──────┐
│   RAG  │     │   RDF    │     │ Sentiment │
│Pipeline│     │ Builder  │     │ Analyzer  │
└───┬────┘     └─────┬────┘     └────┬──────┘
    │                │                │
    └────────────────┼────────────────┘
                     │
        ┌────────────▼────────────┐
        │  Database Layer         │
        │  (database/)            │
        └────────────┬────────────┘
                     │
        ┌────────────▼────────────┐
        │   PostgreSQL/Supabase   │
        │   (9 tables)            │
        └─────────────────────────┘
```

## 🏗️ Architecture Layers

### 1. **Presentation Layer** (FastAPI)
**Location:** `backend/main.py`, `backend/routes/`

- HTTP API endpoints
- Request/response validation with Pydantic
- CORS middleware
- Error handling
- OpenAPI documentation

**Responsibilities:**
- Accept HTTP requests
- Validate input schemas
- Call service layer
- Format and return responses

### 2. **Service Layer** (Business Logic)
**Location:** `backend/services/analysis_service.py`

- Orchestrates complete analysis workflow
- Coordinates between different analyzers
- Manages transactions with database
- Handles data transformation

**Key Services:**
- `AnalysisService`: Main orchestrator for 8-step analysis pipeline
  - Influencer management
  - Data collection
  - Sentiment analysis
  - Semantic analysis
  - RDF generation
  - RAG indexing
  - Database persistence
  - Results calculation

### 3. **Data Access Layer** (Database)
**Location:** `backend/database/`

**Components:**

#### `models.py` - SQLAlchemy ORM
```python
# 9 Data Models
- Influencer          # Profile information
- InfluencerAnalysis  # Analysis results
- Post                # Instagram posts
- Comment             # Comments with sentiment
- RDFOntology         # RDF storage
- RAGIndex            # Vector indexes
- AnalysisQuery       # Query history
```

#### `database.py` - Connection Management
```python
# Session management
- get_db_session()    # Dependency injection
- init_db()           # Initialize tables
- engine              # SQLAlchemy engine with pooling
```

### 4. **Configuration Layer**
**Location:** `backend/config.py`

```python
# 13+ configurable parameters
- ENVIRONMENT         # dev/prod/test
- DATABASE_URL        # PostgreSQL connection
- API settings        # host, port, reload
- RAG parameters      # top_k, relevance threshold
- RDF settings        # namespace, storage path
- Security            # JWT, secret key
- CORS                # Allowed origins
```

### 5. **Integration Layer** (Core Analysis)
**Location:** `src/`

**External Modules:**
- `real_instagram_scraper_v2.py` - Data collection
- `influencer_analyzer.py` - Sentiment + Semantic
- `semantic_web.py` - RDF/OWL generation
- `rag_pipeline.py` - Vector indexing + retrieval

## 📊 Data Flow

### Analysis Request Flow

```
HTTP POST /api/v1/analyze
    │
    ▼
┌─────────────────────────────┐
│ 1. Validate Request         │ (Pydantic Schema)
│    - username               │
│    - posts_limit            │
│    - comments_per_post      │
│    - data_source            │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│ 2. AnalysisService          │
│    .analyze_influencer()    │
└──────────┬──────────────────┘
           │
    ┌──────┴───────┬──────────┬──────────┐
    │              │          │          │
    ▼              ▼          ▼          ▼
┌────────┐  ┌──────────┐  ┌────────┐  ┌──────────┐
│Get/Create│ │Collect  │ │Analyze │ │Generate  │
│Influencer│ │Data     │ │Sentiment│ │RDF       │
└────────┘  └──────────┘  └────────┘  └──────────┘
    │              │          │          │
    └──────────────┴──────────┴──────────┘
           │
           ▼
┌─────────────────────────────┐
│ 3. Index for RAG            │
│    .build_rag_index()       │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│ 4. Store in Database        │
│    - Save influencer        │
│    - Save analysis result   │
│    - Save posts/comments    │
│    - Save RDF/RAG paths     │
└──────────┬──────────────────┘
           │
           ▼
HTTP Response
{
  "status": "success",
  "data": {
    "analysis_id": "uuid",
    "rdf_triples": 915,
    "rag_documents": 52,
    "processing_time": 12.3
  }
}
```

## 🔄 RAG Query Flow

```
HTTP POST /api/v1/query
    │
    ▼
┌─────────────────────────────┐
│ 1. Validate Query Request   │
│    - analysis_id            │
│    - query                  │
│    - top_k                  │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│ 2. Retrieve Analysis        │
│    from database            │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│ 3. Load RAG Index           │
│    from file                │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│ 4. Search Query             │
│    Jaccard Similarity       │
│    Return top_k documents   │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│ 5. Generate Response        │
│    using context            │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│ 6. Save Query Result        │
│    to database              │
└──────────┬──────────────────┘
           │
           ▼
HTTP Response
{
  "query_id": "uuid",
  "query": "...",
  "response": "...",
  "context_documents": [...]
}
```

## 🗄️ Database Schema

```
┌──────────────────┐
│  influencer      │
├──────────────────┤
│ id (UUID)        │ ◄─────────────┐
│ username (str)   │               │
│ followers (int)  │               │
│ engagement_rate  │       ┌─────────────────────┐
│ bio (str)        │       │  influencer_analysis│
│ profile_url (str)│       ├─────────────────────┤
│ verified (bool)  │       │ id (UUID)           │
│ created_at       │       │ influencer_id (FK)  │
│ updated_at       │       │ total_posts         │
└──────────────────┘       │ total_comments      │
                           │ positive_count      │
                           │ negative_count      │
                           │ neutral_count       │
                           │ sentiment_trend     │
                           │ top_brands (JSON)   │
                           │ top_products (JSON) │
                           │ top_topics (JSON)   │
                           │ top_keywords (JSON) │
                           │ rdf_triple_count    │
                           │ rag_document_count  │
                           │ rdf_ontology_path   │
                           │ rag_index_path      │
                           │ processing_time     │
                           │ created_at          │
                           └────────┬────────────┘
                                    │
                    ┌───────────────┼───────────────┐
                    │               │               │
         ┌──────────▼──┐   ┌────────▼────┐  ┌──────▼──────┐
         │ post        │   │ comment     │  │ rdf_ontology│
         ├─────────────┤   ├─────────────┤  ├─────────────┤
         │ id (UUID)   │   │ id (UUID)   │  │ id (UUID)   │
         │ influencer_id   │ post_id (FK)│  │ analysis_id │
         │ caption (str)   │ text (str)  │  │ triple_count│
         │ likes (int) │   │ likes (int) │  │ file_path   │
         │ comments_cnt    │ sentiment   │  │ created_at  │
         │ created_at  │   │ sentiment.. │  └─────────────┘
         │ updated_at  │   │ created_at  │
         └─────────────┘   └─────────────┘
                                        ┌──────────────┐
                                        │ rag_index    │
                                        ├──────────────┤
                                        │ id (UUID)    │
                                        │ analysis_id  │
                                        │ doc_count    │
                                        │ file_path    │
                                        │ created_at   │
                                        └──────────────┘
```

## 🔐 Authentication Flow (Future)

```
┌──────────────┐
│ API Request  │
└──────┬───────┘
       │
       ▼
┌──────────────────────────────┐
│ 1. Extract Token from Header │
│    Authorization: Bearer ... │
└──────┬───────────────────────┘
       │
       ▼
┌──────────────────────────────┐
│ 2. Verify Token              │
│    - Decode JWT              │
│    - Check signature         │
│    - Verify expiration       │
└──────┬───────────────────────┘
       │
       ▼
┌──────────────────────────────┐
│ 3. Get User from Database    │
│    using user_id from token  │
└──────┬───────────────────────┘
       │
       ▼
┌──────────────────────────────┐
│ 4. Attach User to Request    │
│    Continue to route handler │
└──────────────────────────────┘
```

## 📈 Scalability Considerations

### Database Connection Pooling
```python
# backend/database/database.py
pool_size=10      # Connections in pool
max_overflow=20   # Additional connections when needed
```

### Async Processing (Future)
- Background tasks for long-running analyses
- Message queue (RabbitMQ/Celery) for distributed processing
- WebSocket support for real-time updates

### Caching Strategy (Future)
```
Redis Cache
- Analysis results (1 hour TTL)
- RDF indexes (persistent)
- RAG vector indexes (persistent)
- Query results (30 minutes TTL)
```

### Database Optimization
- Indexes on frequently queried fields
- Pagination for list endpoints
- Query optimization with EXPLAIN ANALYZE
- Connection pooling for concurrent requests

## 🚀 Deployment Strategies

### Development
```bash
docker-compose up -d  # Start services
make dev              # Run with reload
```

### Production
```bash
docker-compose up -d --profile production
gunicorn backend.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

### Kubernetes (Future)
- Helm charts
- Rolling updates
- Service mesh (Istio)
- Auto-scaling based on CPU/memory

## 📝 Error Handling

```python
# Global exception handlers in main.py

1. HTTPException          → JSON error response
2. ValidationError        → 422 Unprocessable Entity
3. Database errors        → 500 Internal Server Error
4. Authentication errors  → 401 Unauthorized
5. Permission errors      → 403 Forbidden
6. Not found             → 404 Not Found
```

## 📊 Monitoring & Logging

### Logging Levels
- DEBUG: Development information
- INFO: General operational info
- WARNING: Unexpected situations
- ERROR: Error conditions
- CRITICAL: Critical failures

### Metrics to Track
- Request latency (p50, p95, p99)
- Error rates by endpoint
- Database connection pool usage
- Cache hit rates
- Analysis processing times

## 🔄 CI/CD Pipeline

```
GitHub Push
    ▼
Run Tests (backend/tests.py)
    ▼
Run Linters (flake8, mypy)
    ▼
Build Docker Image
    ▼
Push to Registry
    ▼
Deploy to Environment
```

---

This architecture ensures:
- ✅ Clean separation of concerns
- ✅ Easy testing and maintenance
- ✅ Production scalability
- ✅ Security best practices
- ✅ Database persistence
- ✅ Future expansion capabilities
