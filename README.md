# 🎯 SENTRIX - Sistema Profissional de Análise de Influenciadores

**Status**: ✅ Produção  
**Versão**: 1.0.0  
**Última atualização**: 7 de dezembro de 2025

---

## 📊 O Que é SENTRIX?

Sistema enterprise-grade para análise profunda de influenciadores no Instagram com:

- ✅ **Web Scraping Profissional** - Posts + Comentários + Análise de Sentimento
- ✅ **API Graph Official** - Integração com Instagram Business API
- ✅ **Análise de Sentimento** - Português nativo (positivo/negativo/neutro)
- ✅ **Cache Inteligente** - Reduz requisições em 90%
- ✅ **RAG + RDF** - Análise de contexto com grafos
- ✅ **Monitoramento** - Prometheus + Logging

---

## 🚀 Quick Start (5 minutos)

### 1. Instalar

```bash
cd sentrix
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configurar

```bash
cp .env.example .env
nano .env  # Editar credenciais
```

### 3. Rodar

```bash
# Backend
python -m uvicorn backend.main:app --reload

# Web scraping
python scripts/instagram/scraper_posts_comments.py
```

Acesse: `http://localhost:8000/docs`

---

## 📁 Estrutura

```
sentrix/
├── backend/                    ← API FastAPI
│   ├── routes/
│   │   ├── instagram_scraping.py    ← Scraping consolidado
│   │   ├── instagram_sync.py        ← API oficial
│   │   └── ...
│   └── database/              ← PostgreSQL models
│
├── scripts/                    ← Utilitários
│   ├── instagram/
│   │   ├── scraper_posts_comments.py
│   │   └── generate_token.py
│   └── analysis/
│
├── tests/                      ← Testes
├── cache/                      ← Cache de dados
├── .github/docs/               ← Documentação
└── requirements.txt            ← Dependências
```

---

## 🔧 Endpoints Principais

### Web Scraping

```bash
# Scraping simples
curl -X POST http://localhost:8000/api/instagram/scrape-posts-comments \
  -d '{"username":"nasa","posts_limit":5}'

# Lista cache
curl http://localhost:8000/api/instagram/posts-comments-cache

# Estatísticas
curl http://localhost:8000/api/instagram/posts-comments-stats
```

### API Official

```bash
# Sincronizar (requer token)
curl -X POST http://localhost:8000/api/instagram/sync/nasa \
  -H "Authorization: Bearer seu_token"
```

---

## ✨ Funcionalidades

| Recurso | Status |
|---------|--------|
| Web Scraping (Posts) | ✅ Completo |
| Extração de Comentários | ✅ Completo |
| Análise de Sentimento | ✅ Completo |
| Cache Inteligente | ✅ Completo |
| Retry com Backoff | ✅ Completo |
| API Graph Official | ✅ Funcional |
| RDF/RAG | ✅ Implementado |
| Monitoramento | ✅ Configurado |

---

## 📈 Performance

| Métrica | Valor |
|---------|-------|
| Tempo scraping (1 conta) | ~2-3s |
| Tempo cache lookup | <100ms |
| Taxa de sucesso | ~95% |
| Requisições/hora | 200 (limitadas) |

---

## 📚 Documentação

| Tópico | Link |
|--------|------|
| Arquitetura | [ARCHITECTURE.md](ARCHITECTURE.md) |
| Web Scraping | [POSTS_COMMENTS_SCRAPER.md](POSTS_COMMENTS_SCRAPER.md) |
| Setup Completo | [.github/docs/INSTALLATION.md](.github/docs/INSTALLATION.md) |
| API Reference | [.github/docs/API_REFERENCE.md](.github/docs/API_REFERENCE.md) |
| RDF/RAG | [RAG_RDF_GUIDE.md](RAG_RDF_GUIDE.md) |
| Deploy | [.github/docs/DEPLOYMENT.md](.github/docs/DEPLOYMENT.md) |

---

## 🧪 Testes

```bash
pytest tests/              # Todos
pytest tests/test_api.py   # Específico
pytest --cov=backend tests/ # Com cobertura
```

---

## 🐛 Troubleshooting

**Rate limit (429)**: Aguarde 1 hora  
**Sem comentários**: Instagram bloqueou - tente conta pública  
**Token inválido**: `python scripts/instagram/generate_token.py`

---

## 📞 Suporte

- 📧 Email: lucas@sentrix.com
- 🔗 Issues: GitHub
- 💬 Docs: .github/docs/

---

**Versão**: 1.0.0 | **Última atualização**: 7/12/2025
