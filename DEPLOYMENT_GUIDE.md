# SENTRIX Platform - Deployment Guide

## 🚀 Deploy em Produção

### 1. Requisitos de Sistema

```
CPU: 2+ cores
RAM: 4GB+
Storage: 50GB+ (para dados de análise)
OS: Linux (Ubuntu 20.04+) / Docker
Python: 3.12.3
PostgreSQL: 14+
```

### 2. Preparação

#### 2.1 Clonar e Setup
```bash
cd /home/lucasbastos/sentrix

# Criar ambiente virtual
python3.12 -m venv venv
source venv/bin/activate

# Instalar dependências
pip install -r requirements.txt

# Configurar variáveis de ambiente
cp .env.example .env
# Editar .env com suas configs
```

#### 2.2 Database
```bash
# Criar banco de dados
createdb sentrix_db

# Executar migrations (automático via SQLAlchemy)
python -m alembic upgrade head

# Ou deixar automático no primeiro run
```

#### 2.3 Docker (Recomendado)
```bash
# Build da imagem
docker build -t sentrix:latest .

# Run do container
docker run -d \
  --name sentrix-api \
  -p 8000:8000 \
  -e DATABASE_URL="postgresql://user:pass@db:5432/sentrix_db" \
  -e SECRET_KEY="seu-secret-key-aqui" \
  sentrix:latest

# Docker Compose (3 serviços)
docker-compose up -d
```

### 3. Iniciar Servidor

#### 3.1 Desenvolvimento
```bash
python -m uvicorn backend.main:app --reload --port 8000
```

#### 3.2 Produção com Gunicorn
```bash
gunicorn backend.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --timeout 120 \
  --access-logfile -
```

#### 3.3 Com Supervisor (Recomendado)
```ini
# /etc/supervisor/conf.d/sentrix.conf
[program:sentrix]
command=/home/lucasbastos/sentrix/venv/bin/gunicorn backend.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
directory=/home/lucasbastos/sentrix
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/sentrix/access.log
```

### 4. Nginx Reverse Proxy

```nginx
# /etc/nginx/sites-available/sentrix
upstream sentrix_app {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name api.sentrix.com;

    # Redirecionar para HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name api.sentrix.com;

    # SSL
    ssl_certificate /etc/letsencrypt/live/api.sentrix.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/api.sentrix.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    # Proxy
    location / {
        proxy_pass http://sentrix_app;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
        proxy_request_buffering off;
    }

    # Rate limiting
    location /api {
        limit_req zone=api_limit burst=100 nodelay;
        proxy_pass http://sentrix_app;
    }

    # Static files
    location /docs {
        alias /var/www/sentrix/docs;
    }
}

# Rate limiting
limit_req_zone $binary_remote_addr zone=api_limit:10m rate=10r/s;
```

### 5. SSL com Let's Encrypt

```bash
sudo apt-get install certbot python3-certbot-nginx
sudo certbot certonly --nginx -d api.sentrix.com
```

---

## 🔐 Segurança

### 1. Autenticação

```python
# backend/auth.py - Implementar JWT
from fastapi_jwt_auth import AuthJWT

@app.post("/login")
def login(email: str, password: str):
    # Validar credenciais
    token = create_access_token(user_id)
    return {"access_token": token}

@app.post("/api/v1/companies")
def create_company(data: CompanyCreate, Authorize: AuthJWT = Depends()):
    Authorize.jwt_required()
    user_id = Authorize.get_jwt_subject()
    # ... resto do código
```

### 2. CORS

```python
# backend/main.py
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://app.sentrix.com",
        "https://admin.sentrix.com"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 3. Rate Limiting

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/api/v1/campaigns/monitor-creator")
@limiter.limit("10/minute")
async def monitor_creator(...):
    pass
```

### 4. Variáveis de Ambiente

```bash
# .env
DATABASE_URL=postgresql://user:password@localhost:5432/sentrix_db
SECRET_KEY=super-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DEBUG=False
ENVIRONMENT=production
LOG_LEVEL=INFO
```

### 5. Secrets Management

```bash
# Usar AWS Secrets Manager, HashiCorp Vault, ou Doppler
export DATABASE_URL=$(aws secretsmanager get-secret-value --secret-id sentrix/db-url)
export SECRET_KEY=$(aws secretsmanager get-secret-value --secret-id sentrix/secret-key)
```

---

## 📊 Monitoramento

### 1. Prometheus Metrics

```python
# backend/main.py
from prometheus_client import Counter, Histogram, generate_latest

request_count = Counter(
    'sentrix_requests_total',
    'Total requests',
    ['method', 'endpoint', 'status']
)

request_duration = Histogram(
    'sentrix_request_duration_seconds',
    'Request duration',
    ['method', 'endpoint']
)

@app.middleware("http")
async def track_metrics(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    
    duration = time.time() - start_time
    request_count.labels(
        method=request.method,
        endpoint=request.url.path,
        status=response.status_code
    ).inc()
    
    request_duration.labels(
        method=request.method,
        endpoint=request.url.path
    ).observe(duration)
    
    return response

@app.get("/metrics")
def metrics():
    return generate_latest()
```

### 2. Logging

```python
# backend/logging_config.py
import logging
from logging.handlers import RotatingFileHandler
import json

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        RotatingFileHandler(
            '/var/log/sentrix/app.log',
            maxBytes=10485760,  # 10MB
            backupCount=10
        )
    ]
)

logger = logging.getLogger(__name__)

# Exemplo de uso
logger.info("Company created", extra={
    "company_id": company.id,
    "user_id": user.id
})
```

### 3. Health Check

```python
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0",
        "database": "connected",
        "cache": "connected"
    }
```

### 4. Alertas

```bash
# /etc/monitoring/sentrix-alerts.yml (Prometheus)
- alert: SentrixAPIDown
  expr: up{job="sentrix"} == 0
  for: 5m
  annotations:
    summary: "Sentrix API is down"
    action: "Check server status and logs"

- alert: HighErrorRate
  expr: rate(sentrix_requests_total{status="500"}[5m]) > 0.05
  for: 5m
  annotations:
    summary: "High error rate detected"
```

---

## 🔄 CI/CD

### 1. GitHub Actions

```yaml
# .github/workflows/deploy.yml
name: Deploy SENTRIX

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.12'
      
      - name: Install dependencies
        run: pip install -r requirements.txt
      
      - name: Run tests
        run: pytest tests/
      
      - name: Linting
        run: flake8 backend/ src/

  deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Deploy to production
        run: |
          ssh deploy@api.sentrix.com << 'EOF'
          cd /home/lucasbastos/sentrix
          git pull origin main
          source venv/bin/activate
          pip install -r requirements.txt
          supervisorctl restart sentrix
          EOF
```

### 2. Docker Registry

```bash
# Build e push para Docker Hub
docker build -t sentrix:latest .
docker tag sentrix:latest myregistry/sentrix:latest
docker push myregistry/sentrix:latest

# Pull e run em produção
docker pull myregistry/sentrix:latest
docker-compose up -d
```

---

## 📈 Scaling

### 1. Horizontal (Múltiplos servidores)

```yaml
# docker-compose.yml
version: '3.9'

services:
  api1:
    image: sentrix:latest
    ports:
      - "8001:8000"
    environment:
      - WORKER_ID=1

  api2:
    image: sentrix:latest
    ports:
      - "8002:8000"
    environment:
      - WORKER_ID=2

  db:
    image: postgres:14
    volumes:
      - db_data:/var/lib/postgresql/data

  cache:
    image: redis:7

  nginx:
    image: nginx:latest
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf

volumes:
  db_data:
```

### 2. Caching com Redis

```python
# backend/cache.py
import redis
from functools import wraps

redis_client = redis.Redis(host='localhost', port=6379, db=0)

def cache_result(expire_time=3600):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            cache_key = f"{func.__name__}:{str(args)}:{str(kwargs)}"
            
            # Tentar obter do cache
            cached = redis_client.get(cache_key)
            if cached:
                return json.loads(cached)
            
            # Executar função
            result = await func(*args, **kwargs)
            
            # Armazenar em cache
            redis_client.setex(
                cache_key,
                expire_time,
                json.dumps(result, default=str)
            )
            
            return result
        return wrapper
    return decorator

# Uso
@app.get("/api/v1/companies/{id}")
@cache_result(expire_time=3600)
async def get_company(id: str, db: Session = Depends()):
    return db.query(Company).filter(Company.id == id).first()
```

### 3. Job Queue (Celery)

```python
# backend/tasks.py
from celery import Celery

celery_app = Celery('sentrix')
celery_app.conf.broker_url = 'redis://localhost:6379/0'
celery_app.conf.result_backend = 'redis://localhost:6379/0'

@celery_app.task
def analyze_creator_async(username: str, company_id: str):
    """Task para análise em background"""
    from backend.services.analysis_service import AnalysisService
    from backend.database.database import SessionLocal
    
    db = SessionLocal()
    try:
        service = AnalysisService(db)
        result = service.analyze_influencer(username)
        return result
    finally:
        db.close()

# Uso
@app.post("/api/v1/campaigns/discover-creators/{id}/auto-scan")
async def auto_scan_creators(company_id: str):
    task = analyze_creator_async.delay(username, company_id)
    return {"task_id": task.id, "status": "queued"}
```

---

## 🧹 Manutenção

### 1. Backup Automático

```bash
#!/bin/bash
# /usr/local/bin/backup-sentrix.sh

BACKUP_DIR="/backups/sentrix"
DATE=$(date +%Y%m%d_%H%M%S)

# Database backup
pg_dump sentrix_db > $BACKUP_DIR/db_$DATE.sql
gzip $BACKUP_DIR/db_$DATE.sql

# Data files backup
tar -czf $BACKUP_DIR/data_$DATE.tar.gz /home/lucasbastos/sentrix/data/

# Upload para S3
aws s3 cp $BACKUP_DIR/ s3://sentrix-backups/$DATE/ --recursive

# Manter últimos 30 dias
find $BACKUP_DIR -type f -mtime +30 -delete

# Log
echo "Backup completed at $DATE" >> /var/log/sentrix/backup.log
```

### 2. Database Maintenance

```sql
-- Executar semanalmente
VACUUM ANALYZE;
REINDEX DATABASE sentrix_db;

-- Limpar dados antigos (> 1 ano)
DELETE FROM influencer_analyses 
WHERE created_at < NOW() - INTERVAL '1 year';

-- Otimizar índices
EXPLAIN ANALYZE
SELECT * FROM influencer_analyses 
WHERE influencer_id = 'xxx';
```

### 3. Log Rotation

```bash
# /etc/logrotate.d/sentrix
/var/log/sentrix/*.log {
    daily
    rotate 30
    compress
    delaycompress
    notifempty
    create 0640 sentrix sentrix
    sharedscripts
    postrotate
        supervisorctl restart sentrix
    endscript
}
```

---

## 🆘 Troubleshooting

### Problema: "Connection refused"
```bash
# Verificar se PostgreSQL está rodando
sudo systemctl status postgresql

# Verificar porta
netstat -tulpn | grep 5432

# Reconectar
psql -h localhost -U sentrix_user -d sentrix_db
```

### Problema: "Memory leak"
```bash
# Monitorar uso de memória
top -p $(pgrep -f gunicorn)

# Restart graceful
supervisorctl restart sentrix

# Ou com zero downtime
kill -USR2 $(cat /var/run/sentrix.pid)
```

### Problema: "Slow queries"
```sql
-- Ativar query logging
SET log_statement = 'all';
SET log_min_duration_statement = 1000;  -- 1 segundo

-- Analisar queries lentas
SELECT * FROM pg_stat_statements 
ORDER BY total_time DESC LIMIT 10;
```

---

## 📞 Support & Contact

- 📧 Email: support@sentrix.com
- 💬 Slack: #sentrix-support
- 🐛 Issues: github.com/sentrix/platform
- 📖 Docs: https://docs.sentrix.com

---

**Última atualização:** 07/12/2025  
**Versão:** 1.0.0  
**Status:** ✅ Production Ready
