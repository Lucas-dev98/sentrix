# 🚀 SENTRIX - Complete Pipeline com RAG + RDF + Dados Reais

## O que foi implementado

### 1. **RAG (Retrieval-Augmented Generation)**
- Vector store para indexar comentários e análises
- Busca por similaridade de texto
- Recuperação de contexto relevante
- Geração de insights baseados em documentos

```python
from src.rag_pipeline import RAGPipeline

rag = RAGPipeline()
rag.index_analysis_result(analysis_result)
response = rag.query_influencer("natgeo", "Qual é o sentimento geral?")
```

### 2. **RDF/Web Semântica**
- Ontologia completa para influenciadores
- Triplas RDF com relacionamentos
- SPARQL queries
- Exportação em Turtle, XML e JSON-LD

```python
from src.semantic_web import SemanticWebBuilder

web_builder = SemanticWebBuilder()
ontology = web_builder.build_from_analysis(result)
ontology.export_rdf(format="turtle", filename="analysis.ttl")
```

### 3. **Dados REAIS do Instagram**
- Integração com `instagrapi` (biblioteca oficial não-oficial)
- Coleta de perfis, posts e comentários reais
- Conversão de dados para análise
- Rate limiting automático

```python
from src.real_instagram_scraper import get_real_instagram_scraper

scraper = get_real_instagram_scraper("seu_username", "sua_senha")
data = scraper.get_full_profile_data("natgeo", posts_limit=10)
```

### 4. **Análise de Sentimento Integrada**
- Análise de sentimento em tempo real
- Análise semântica com NER
- Distribuição de sentimentos
- Tendências agregadas

## Como Usar

### Modo Demonstração (dados simulados)

```bash
python pipeline.py
# Escolha opção 1
```

### Modo Dados Reais (Instagram)

```bash
# Instalar dependência
pip install instagrapi

# Executar
python pipeline.py
# Escolha opção 2
# Forneça suas credenciais do Instagram
```

## Arquivos Criados

### Core Modules
- `src/real_instagram_scraper.py` - Coleta dados REAIS do Instagram
- `src/rag_pipeline.py` - Pipeline RAG completo
- `src/semantic_web.py` - Ontologia e Web Semântica (RDF)
- `src/influencer_analyzer.py` - Análise integrada
- `pipeline.py` - Script executável principal

### Outputs
- `dados_reais_*.json` - Dados coletados do Instagram
- `analise_*.json` - Resultados de análise
- `*_ontology.ttl` - Grafo RDF em formato Turtle
- `*_rag_index.json` - Índice RAG

## Arquitetura

```
┌─────────────────────────────────────────────────────────┐
│         PIPELINE SENTRIX - Arquitetura                 │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  [Instagram Real] ──→ [RealInstagramScraper]          │
│                              │                         │
│                              ↓                         │
│  [Dados Reais] ──→ [InfluencerAnalyzer]               │
│                              │                         │
│        ┌─────────────────────┼─────────────────────┐   │
│        ↓                     ↓                     ↓   │
│   [RAG Pipeline]     [Sentiment Analysis]    [RDF Web]│
│        │                     │                     │   │
│        ↓                     ↓                     ↓   │
│   Vector Store       Sentiment Scores       Ontology  │
│   + Retrieval       + Tendências + Trends  + SPARQL   │
│        │                     │                     │   │
│        └─────────────────────┼─────────────────────┘   │
│                              ↓                         │
│                    [Insights & Responses]              │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

## Fluxo de Dados

### 1. Coleta de Dados
```
Instagram API (instagrapi)
    ↓
Perfil do Influenciador
    ↓
Posts Recentes
    ↓
Comentários de Posts
    ↓
Dados Estruturados
```

### 2. Análise
```
Dados Estruturados
    ↓
├─→ Análise de Sentimento (POSITIVE/NEGATIVE/NEUTRAL)
├─→ Análise Semântica (Entities, Topics, Keywords)
└─→ Agregação de Métricas

    ↓
Resultado Completo
```

### 3. Indexação e Recuperação (RAG)
```
Análise Completa
    ↓
├─→ Perfil Index
├─→ Comentários Index
├─→ Insights Index
    ↓
Vector Store com Embeddings
    ↓
Queries de Usuário → Recuperação de Contexto → Geração de Insights
```

### 4. Representação Semântica (RDF)
```
Análise Completa
    ↓
Criação de Ontologia RDF
    ↓
├─→ Classes (Influencer, Post, Comment, Sentiment)
├─→ Propriedades (hasFollowers, hasSentiment, etc)
├─→ Instâncias (dados específicos)
    ↓
Grafo RDF
    ↓
├─→ Exportação Turtle
├─→ Exportação JSON-LD
└─→ SPARQL Queries
```

## Exemplos de Queries

### RAG Queries
```python
# Recuperar contexto
context = rag.retrieve_context("qual é o sentimento sobre Nike?")

# Query estruturada
response = rag.query_influencer(
    "natgeo",
    "Como é o sentimento em relação a marcas de tecnologia?"
)
```

### SPARQL Queries
```sparql
# Marcas mencionadas
SELECT ?brand (COUNT(?brand) as ?mentions)
WHERE {
    ?comment a sentrix:Comment .
    ?comment sentrix:mentionsBrand ?brand .
}
GROUP BY ?brand
ORDER BY DESC(?mentions)

# Sentimentos por tópico
SELECT ?topic ?sentiment
WHERE {
    ?comment sentrix:hasTopic ?topicNode .
    ?topicNode rdfs:label ?topic .
    ?comment sentrix:hasSentiment ?sentiment .
}
```

## Instalação de Dependências

### Obrigatório
```bash
pip install rdflib  # Para RDF/Semantic Web
```

### Para Dados Reais
```bash
pip install instagrapi  # Para coletar dados reais do Instagram
```

### Opcional (para funcionalidades avançadas)
```bash
pip install torch sentence-transformers  # Para embeddings reais
pip install spacy  # Para NER avançado
python -m spacy download pt_core_news_sm  # Modelo português
```

## Status Implementação

✅ **Completo:**
- RAG Pipeline (indexação e recuperação)
- RDF/Web Semântica (ontologia e SPARQL)
- Real Instagram Scraper (instagrapi)
- Análise de Sentimento integrada
- Pipeline completo (demo + real)

⏳ **Melhorias Futuras:**
- Embeddings reais com Sentence Transformers
- NER avançado com spaCy
- Caching de dados
- Autenticação 2FA do Instagram
- Exportação para GraphDB/Virtuoso
- API REST com FastAPI
- Dashboard com Streamlit

## Próximos Passos

1. **Instalar dependências:**
   ```bash
   pip install rdflib instagrapi
   ```

2. **Executar em modo demo:**
   ```bash
   python pipeline.py
   ```

3. **Usar com dados reais:**
   ```bash
   python pipeline.py
   # Escolha modo 2 e forneça suas credenciais
   ```

4. **Integrar com seu workflow:**
   ```python
   from src.real_instagram_scraper import get_real_instagram_scraper
   from src.influencer_analyzer import InfluencerAnalyzer
   from src.rag_pipeline import RAGPipeline
   from src.semantic_web import SemanticWebBuilder
   
   # Seu código aqui
   ```

## Documentação Completa

Veja os arquivos para documentação detalhada:
- `src/real_instagram_scraper.py` - Scraping real
- `src/rag_pipeline.py` - RAG e retrieval
- `src/semantic_web.py` - RDF e ontologia
- `src/influencer_analyzer.py` - Análise integrada

---

**Versão:** 1.0.0  
**Data:** 6 de Dezembro de 2025  
**Status:** Production Ready com Demo  
**Suporte a:** Python 3.10+
