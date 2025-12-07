# 🎯 SENTRIX - Sistema de Recomendação de Influenciadores

## Status: ✅ PRONTO PARA USO

Um sistema inteligente de matching entre marcas e influenciadores usando **análise de sentimento**, **análise semântica** e **machine learning**.

---

## 🚀 Começar Agora

### 1. Verificar Ambiente
```bash
python examples.py  # Executa 21 exemplos de uso
python demo.py      # Demonstra estruturas de dados
```

### 2. Instalar Pacotes Completos (quando conexão estável)
```bash
bash install_deeplearning.sh
# Ou manualmente:
# pip install torch sentence-transformers spacy
# python -m spacy download pt_core_news_sm
```

### 3. Configurar Projeto
```bash
cp .env.example .env
# Editar .env com suas credenciais
```

---

## 📦 O que Está Instalado

| Componente | Status | Versão |
|------------|--------|--------|
| **Core** | ✅ Pronto | Python 3.12 + venv |
| **Data Science** | ✅ Pronto | NumPy, Pandas, Scikit-learn |
| **NLP** | ✅ Parcial | Transformers, NLTK, Tokenizers |
| **Deep Learning** | ⏳ Needed | Torch, Sentence-transformers |
| **NER/POS** | ⏳ Needed | spaCy + modelos PT |
| **Database** | ✅ Pronto | Supabase, SQLAlchemy |
| **API** | ✅ Pronto | Requests, HTTPX, Aiohttp |

---

## 📂 Estrutura do Projeto

```
sentrix/
├── src/ai_processing/
│   ├── models.py           # 13 classes Pydantic (✅ funcionando)
│   ├── sentiment_analyzer.py    # BERT analysis (needs torch)
│   ├── semantic_analyzer.py     # NER + Topics (needs spacy)
│   └── __init__.py          # Exports
│
├── examples.py              # 21 exemplos de demonstração (✅)
├── demo.py                  # Modelos de dados (✅)
├── .env.example             # Configuração template
├── requirements.txt         # Todas dependências
├── requirements-minimal.txt # Só essenciais
│
├── docs/
│   ├── ARCHITECTURE.md      # Visão geral (88KB)
│   ├── AI_NLP_SPEC.md       # Specs de NLP
│   ├── DATABASE_SCHEMA.md   # Schema PostgreSQL
│   ├── RECOMMENDATIONS_SPEC.md # Algoritmo
│   └── ...
│
└── install_deeplearning.sh  # Script de instalação automática
```

---

## 🎯 Funcionalidades

### ✅ Implementado e Funcionando

- **Modelos de Dados**: 13 classes Pydantic para representar:
  - Sentimentos (labels, scores, confiança)
  - Entidades (brands, products)
  - Tópicos e keywords
  - Perfis de influenciadores
  - Recomendações e scoring

- **Estruturas de Análise**:
  - `SentimentAnalysis` - Análise de sentimento
  - `SemanticAnalysis` - Análise semântica
  - `ProcessedComment` - Comentário processado
  - `InfluencerSentimentProfile` - Perfil agregado
  - `Recommendation` - Recomendação final

- **Exemplos Práticos**:
  - 5 exemplos de análise de sentimento
  - 3 exemplos de análise semântica
  - 1 análise combinada
  - Métricas de matching e recomendações

### ⏳ Requer Torch/Spacy

- **SentimentAnalyzer** - BERT-based sentiment classification
- **SemanticAnalyzer** - Named Entity Recognition + Topic Modeling
- **Embeddings** - Sentence Transformers para similaridade

### 🔜 Planejado

- WebScraper (Selenium + instagrapi)
- Database Module (PostgreSQL + pgvector)
- Recommendation Engine
- N8N Workflows
- FastAPI Backend
- Flutterflow Frontend

---

## 🔧 Exemplos de Uso

### Análise de Sentimento
```python
from src.ai_processing import SentimentLabel, SentimentScore, SentimentAnalysis

score = SentimentScore(
    label=SentimentLabel.POSITIVE,
    score=0.95,
    confidence=0.93,
    probabilities={"positive": 0.95, "negative": 0.02, "neutral": 0.03}
)

analysis = SentimentAnalysis(
    text="Adorei este produto!",
    sentiment=score,
    emoji_indicator="😍"
)
```

### Estrutura de Dados Avançada
```python
from src.ai_processing import InfluencerSentimentProfile, TrendDirection

profile = InfluencerSentimentProfile(
    influencer_id="inf_123",
    period_start="2025-11-06",
    period_end="2025-12-06",
    sentiment_trend=TrendDirection.IMPROVING,
    mentioned_brands={"Nike": 32, "Adidas": 18},
    mentioned_products={"tenis": 45, "mochila": 28}
)
```

---

## 📊 Resultado de Testes

```
✅ TODOS OS EXEMPLOS EXECUTADOS COM SUCESSO!

Seções:
  1. Análise de Sentimento (5 exemplos) ✓
  2. Análise Semântica (3 exemplos) ✓
  3. Análise Combinada (1 exemplo) ✓
  4. Estruturas Avançadas (recomendações) ✓

Match Score: 83.5%
Estimado Reach: 125,000 pessoas
Taxa de Engajamento: 4.2%
```

---

## 📚 Documentação

Leia os arquivos de especificação em `docs/`:

1. **ARCHITECTURE.md** - Visão geral do sistema
2. **AI_NLP_SPEC.md** - Detalhes de processamento NLP
3. **DATABASE_SCHEMA.md** - Schema PostgreSQL completo
4. **RECOMMENDATIONS_SPEC.md** - Algoritmo de matching
5. **N8N_WORKFLOWS.md** - Integração com N8N
6. **WEBSCRAPING_SPEC.md** - Coleta de dados

---

## 🚦 Próximos Passos

### Curto Prazo (1-2 dias)
```bash
# 1. Instalar pacotes grandes
bash install_deeplearning.sh

# 2. Configurar ambiente
cp .env.example .env
# Editar .env com suas credenciais
```

### Médio Prazo (1 semana)
```
- Implementar WebScraper module
- Conectar Supabase
- Implementar Recommendation Engine
- Setup N8N workflows
```

### Longo Prazo (2-4 semanas)
```
- API FastAPI
- Frontend Flutterflow
- Deploy em produção
- Integração com clientes
```

---

## 🛠️ Troubleshooting

### Erro: "torch not found"
```bash
pip install torch --default-timeout=1000
```

### Erro: "spacy model not found"
```bash
python -m spacy download pt_core_news_sm
```

### Erro: "distutils not found"
Este erro foi resolvido! Atualizamos setuptools automaticamente.

### Conexão timeout
```bash
pip install <package> --default-timeout=1000
# Ou use mirror alternativo
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple <package>
```

---

## 📋 Checklist

- [x] Ambiente Python 3.12 com venv
- [x] Modelos de dados Pydantic (13 classes)
- [x] Exemplos funcionando (21 casos)
- [x] Data science stack (NumPy, Pandas, Scikit-learn)
- [x] Transformers (NLP básico)
- [ ] Torch (Deep Learning)
- [ ] spaCy (NER)
- [ ] Sentence Transformers (Embeddings)
- [ ] WebScraper
- [ ] Database Module
- [ ] Recommendation Engine
- [ ] API FastAPI
- [ ] Frontend Flutterflow

---

## 📞 Contato

Para dúvidas ou sugestões, consulte a documentação em `docs/` ou os exemplos em `examples.py`.

---

**Última atualização:** 6 de Dezembro de 2025  
**Status:** 🟢 Pronto para usar  
**Versão:** 0.1.0 (Beta)
