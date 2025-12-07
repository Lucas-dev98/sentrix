# FASE 1: Production Ready - Documentação Completa

## 📋 Visão Geral

A **Fase 1: Production Ready** implementa os componentes críticos de segurança, performance e monitoramento necessários para levar o SENTRIX para produção.

### Objetivos Alcançados ✅

- ✅ Autenticação JWT com registro e login
- ✅ Rate limiting por IP e por usuário
- ✅ Monitoramento com Prometheus e métricas
- ✅ Testes de carga com Locust
- ✅ Audit trail completo
- ✅ API Keys para integração

---

## 🔐 Autenticação JWT

### Componentes

```
backend/security.py              # Core JWT logic
backend/routes/auth.py           # Endpoints de autenticação
backend/database/models.py       # User + APIKey + AuditLog models
```

### Funcionalidades

#### 1. Registro de Usuário
```bash
POST /api/auth/register
Content-Type: application/json

{
  "username": "johndoe",
  "email": "john@example.com",
  "password": "secure_password_123"
}
```

**Response (201)**:
```json
{
  "id": 1,
  "username": "johndoe",
  "email": "john@example.com",
  "created_at": "2025-12-06T10:30:00",
  "is_active": true
}
```

#### 2. Login
```bash
POST /api/auth/login
Content-Type: application/json

{
  "email": "john@example.com",
  "password": "secure_password_123"
}
```

**Response (200)**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

#### 3. Refresh Token
```bash
POST /api/auth/refresh
Content-Type: application/json

{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

#### 4. Get Current User
```bash
GET /api/auth/me
Authorization: Bearer <access_token>
```

#### 5. Change Password
```bash
POST /api/auth/change-password
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "old_password": "current_password",
  "new_password": "new_password_123"
}
```

### Segurança

- **Password Hashing**: bcrypt com salt aleatório
- **Token Expiration**: 
  - Access Token: 30 minutos
  - Refresh Token: 7 dias
- **JWT Claims**:
  - `user_id`: ID do usuário
  - `email`: Email do usuário
  - `username`: Nome de usuário
  - `exp`: Tempo de expiração
  - `type`: Tipo de token (access/refresh)

### Uso Programático

```python
from backend.security import hash_password, verify_password, create_tokens

# Hash password
hashed = hash_password("mypassword")

# Verify password
is_correct = verify_password("mypassword", hashed)

# Create tokens
tokens = create_tokens(
    user_id=1,
    email="user@example.com",
    username="johndoe"
)

print(f"Access: {tokens.access_token}")
print(f"Refresh: {tokens.refresh_token}")
```

---

## ⚡ Rate Limiting

### Configuração

```python
# backend/rate_limiter.py

RATE_LIMITS = {
    "auth_register": "5/minute",        # 5 registrations
    "auth_login": "10/minute",          # 10 login attempts
    "auth_refresh": "30/minute",        # 30 refreshes
    
    "api_read": "100/minute",           # 100 reads
    "api_write": "30/minute",           # 30 writes
    "api_analysis": "10/minute",        # 10 analyses
}
```

### Aplicando Rate Limiting

```python
from fastapi import FastAPI
from slowapi import Limiter
from backend.rate_limiter import limiter

app = FastAPI()
app.state.limiter = limiter

@app.get("/api/data")
@limiter.limit("100/minute")
async def get_data(request: Request):
    return {"data": "..."}
```

### Resposta ao Limite Excedido

```
HTTP 429 Too Many Requests

{
  "detail": "Rate limit exceeded: 100 per minute"
}
```

---

## 📊 Monitoramento e Métricas

### Prometheus Metrics

```
backend/monitoring.py    # Prometheus integration
```

### Métricas Coletadas

#### Requisições
- `sentrix_requests_total`: Total de requisições por método/endpoint/status
- `sentrix_request_duration_seconds`: Latência das requisições

#### Banco de Dados
- `sentrix_db_query_duration_seconds`: Latência de queries
- `sentrix_db_connections`: Conexões ativas/idle

#### Autenticação
- `sentrix_login_attempts_total`: Tentativas de login (sucesso/falha)
- `sentrix_token_refreshes_total`: Refreshes de token

#### Análises
- `sentrix_analysis_tasks_total`: Tasks de análise (tipo/status)
- `sentrix_analysis_duration_seconds`: Duração de análises

#### Erros e Limites
- `sentrix_errors_total`: Total de erros por tipo/endpoint
- `sentrix_rate_limit_hits_total`: Hits de rate limit

#### Cache
- `sentrix_cache_hits_total`: Hits de cache
- `sentrix_cache_misses_total`: Misses de cache

### Endpoints de Monitoramento

#### Health Check
```bash
GET /api/health
```

**Response**:
```json
{
  "status": "healthy",
  "timestamp": "2025-12-06T10:30:00",
  "components": {
    "database": "connected",
    "cache": "available"
  },
  "error_rate": "0.05%"
}
```

#### Prometheus Metrics
```bash
GET /api/metrics
```

**Response**:
```
# HELP sentrix_requests_total Total requests
# TYPE sentrix_requests_total counter
sentrix_requests_total{endpoint="/api/analysis/influencer/natgeo",method="GET",status="200"} 142.0
sentrix_requests_total{endpoint="/api/auth/login",method="POST",status="200"} 35.0
sentrix_requests_total{endpoint="/api/auth/login",method="POST",status="401"} 5.0

# HELP sentrix_request_duration_seconds Request duration in seconds
# TYPE sentrix_request_duration_seconds histogram
sentrix_request_duration_seconds_bucket{endpoint="/api/analysis/influencer/natgeo",method="GET",le="0.005"} 12.0
sentrix_request_duration_seconds_bucket{endpoint="/api/analysis/influencer/natgeo",method="GET",le="0.01"} 45.0
...
```

### Integração com Prometheus

**docker-compose.yml**:
```yaml
prometheus:
  image: prom/prometheus:latest
  ports:
    - "9090:9090"
  volumes:
    - ./prometheus.yml:/etc/prometheus/prometheus.yml
  command:
    - '--config.file=/etc/prometheus/prometheus.yml'
```

**prometheus.yml**:
```yaml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'sentrix'
    static_configs:
      - targets: ['localhost:8000']
    metrics_path: '/api/metrics'
```

### Integração com Grafana

**Dashboard Exemplo**:
- Requisições por segundo (RPS)
- Latência (p50, p95, p99)
- Taxa de erro
- Distribuição de status codes
- Performance por endpoint
- Uso de conexões DB
- Taxa de cache hit

---

## 🧪 Testes de Carga

### Setup

```bash
pip install locust

# Verificar instalação
locust --version
```

### Executar Testes

#### Teste Leve (10 usuários, 1 minuto)
```bash
locust -f tests/test_load.py \
    -H http://localhost:8000 \
    -u 10 \
    -r 1 \
    -t 1m \
    --headless
```

#### Teste Médio (50 usuários, 5 minutos)
```bash
locust -f tests/test_load.py \
    -H http://localhost:8000 \
    -u 50 \
    -r 5 \
    -t 5m \
    --headless
```

#### Teste Pesado (100 usuários, 15 minutos)
```bash
locust -f tests/test_load.py \
    -H http://localhost:8000 \
    -u 100 \
    -r 10 \
    -t 15m \
    --headless
```

#### Interface Web (Recomendado)
```bash
locust -f tests/test_load.py -H http://localhost:8000
# Abrir http://localhost:8089
```

### Interpretar Resultados

```
Type        Name                              # reqs  # fails |   Avg     Min     Max  
----------- ------------------------------------------------- | -------- -------- --------
GET         /api/analysis/influencer/{id}     1542    0      |   125     54      1234
POST        /api/auth/login                   342     2      |   85      42      987
GET         /api/auth/me                      1876    0      |   45      12      345
POST        /api/auth/register                85      0      |   156     98      456
...
```

**Métricas Importantes**:
- **# reqs**: Número de requisições
- **# fails**: Número de falhas
- **Avg**: Latência média (ms)
- **Min/Max**: Latência mínima/máxima

### Cenários de Teste

**tests/test_load.py** inclui:

1. **SentrixAPIUser**: Usuário normal com atividades variadas
2. **AdminUser**: Usuário admin verificando métricas
3. **LightLoadTest**: Teste leve (10 usuários)
4. **MediumLoadTest**: Teste médio (50 usuários)
5. **HeavyLoadTest**: Teste pesado (100+ usuários)

---

## 🔍 Audit Trail

### Eventos Logados

```python
# Login bem-sucedido
AuditLog(
    user_id=1,
    action="user_login",
    status="success"
)

# Falha de login
AuditLog(
    user_id=None,
    action="login_failed",
    details={"email": "attacker@example.com"},
    status="failed"
)

# Mudança de senha
AuditLog(
    user_id=1,
    action="password_changed",
    status="success"
)

# Análise de influencer
AuditLog(
    user_id=1,
    action="analysis_run",
    resource="@natgeo",
    status="success"
)
```

### Consultar Audit Logs

```python
from sqlalchemy.orm import Session
from backend.database.models import AuditLog

def get_user_activity(db: Session, user_id: int):
    logs = db.query(AuditLog).filter(
        AuditLog.user_id == user_id
    ).order_by(AuditLog.created_at.desc()).limit(100).all()
    
    for log in logs:
        print(f"{log.created_at}: {log.action} - {log.status}")
```

---

## 🛡️ Boas Práticas de Segurança

### 1. Variáveis de Ambiente
```bash
# .env
SECRET_KEY=your-super-secret-key-change-in-production
DATABASE_URL=postgresql://user:pass@localhost/sentrix
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### 2. Senhas Fortes
- Mínimo 8 caracteres
- Misturar maiúsculas, minúsculas, números, símbolos
- Usar bcrypt com salt

### 3. Rate Limiting
- Implementado em todos os endpoints
- Diferentes limites para públicos vs autenticados
- Monitoramento de abuso

### 4. HTTPS em Produção
```bash
# nginx.conf
server {
    listen 443 ssl http2;
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    location / {
        proxy_pass http://localhost:8000;
    }
}
```

### 5. CORS Restritivo
```python
# config.py
ALLOWED_ORIGINS = [
    "https://app.sentrix.com",
    "https://admin.sentrix.com"
]
```

---

## 📈 Próximas Etapas (Fase 2)

- [ ] N8N Integration para automação
- [ ] Webhooks para eventos
- [ ] Supabase sync
- [ ] Slack/Email alerting

---

## 📞 Suporte

**Problemas Comuns**:

1. **"Invalid credentials"** → Verifique email/senha
2. **"Rate limit exceeded"** → Aguarde 1 minuto
3. **"Token expired"** → Use refresh token
4. **"User inactive"** → Contate administrador

---

**Status**: ✅ Fase 1 Completa
**Última Atualização**: 6 de dezembro de 2025
**Versão**: 1.1.0
