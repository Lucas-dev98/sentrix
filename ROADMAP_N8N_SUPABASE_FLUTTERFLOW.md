# 🚀 Roadmap Completo: Webscraping + IA + N8N + Supabase + Flutterflow

**Objetivo:** Criar um sistema inteligente de recomendação de influenciadores para empresas, usando análise de sentimento + análise semântica, com coleta automatizada via webscraping.

---

## 📋 Índice
1. [Fluxo Geral do Sistema](#fluxo-geral)
2. [Passo a Passo Completo](#passo-a-passo)
3. [Divisão Modular da Solução](#divisão-modular)
4. [Implementação Técnica por Ferramenta](#implementação-técnica)
5. [Roadmap de Desenvolvimento](#roadmap-desenvolvimento)

---

## 🔄 Fluxo Geral do Sistema {#fluxo-geral}

```
┌─────────────────────────────────────────────────────────────────────┐
│                        INSTAGRAM                                    │
│              (Perfis, Posts, Comentários, Métricas)                │
└────────────────┬────────────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    WEBSCRAPING (N8N)                                │
│   • Extração de comentários e métricas públicas                    │
│   • Agendamento automático de coleta                                │
│   • Tratamento de erros e retries                                   │
└────────────────┬────────────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│            IA: ANÁLISE DE SENTIMENTO + SEMÂNTICA (N8N)             │
│   ┌──────────────────────┐   ┌──────────────────────┐             │
│   │ SENTIMENTO           │   │ SEMÂNTICA            │             │
│   │ • Positivo/Negativo  │   │ • Extração Entidades │             │
│   │ • Scores 0-1         │   │ • Tópicos (LDA)      │             │
│   │ • Polaridade         │   │ • Embeddings         │             │
│   └──────────────────────┘   └──────────────────────┘             │
│                                                                     │
│   → Score Unificado: Alinhamento (Sentimento + Semântica)         │
└────────────────┬────────────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│        BASE DE DADOS (Supabase PostgreSQL + pgvector)              │
│   • Influenciadores (perfis, scores, tópicos, embeddings)         │
│   • Análises (histórico de sentimento + semântica)                 │
│   • Empresas (campanhas, critérios de match)                       │
│   • Matches e Recomendações                                         │
│   • Logs de processamento                                           │
└────────────────┬────────────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│    ANÁLISE E RECOMENDAÇÕES (Supabase Edge Functions + N8N)         │
│   • Matching de Influenciadores ↔ Empresas                          │
│   • Filtragem de desalinhados (sentimento ↓ ou tópicos ✗)          │
│   • Sugestões de melhorias para creators                            │
│   • Relatórios e Insights                                           │
└────────────────┬────────────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│        FRONTEND (Flutterflow + API Supabase)                        │
│   • Dashboards para Empresas                                        │
│   • Perfis de Influenciadores com Scores                            │
│   • Gráficos de Sentimento + Tópicos Semânticos                    │
│   • Filtros Avançados                                               │
│   • Feedback Loop para Refinamento                                  │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 📍 Passo a Passo Completo {#passo-a-passo}

### **FASE 1: Configuração Inicial (Semana 1)**

#### Passo 1.1: Setup Supabase
**Objetivo:** Criar infra de dados e autenticação
```
1. Criar projeto Supabase
   - Database: PostgreSQL
   - Auth: Configurar email/senha
   - Storage: Para uploads

2. Instalar extensão pgvector (para buscas semânticas)
   CREATE EXTENSION IF NOT EXISTS vector;

3. Criar schema inicial:
   - Tabelas: influencers, companies, analyses, matches
   - Foreign keys e indexes
   - Row Level Security (RLS) para privacidade
```

#### Passo 1.2: Setup N8N
**Objetivo:** Criar orquestrador de workflows
```
1. Deploy N8N (docker ou n8n.cloud)
2. Conectar credenciais:
   - Supabase (API key)
   - APIs de IA (OpenAI/Hugging Face)
   - Serviço de scraping (opcional: Bright Data/ScrapingBee)
3. Configurar nodes base para testes
```

#### Passo 1.3: Setup Flutterflow
**Objetivo:** Estrutura frontend
```
1. Criar projeto Flutterflow
2. Conectar Data Source: Supabase
3. Design template para login e dashboard básico
```

---

### **FASE 2: Coleta de Dados (Semana 2)**

#### Passo 2.1: Implementar Webscraping em N8N
**Workflow N8N: "Scrape Instagram Data"**

```
Nodes:
1. Trigger: Scheduled (diário às 2 AM)
2. Webhook: Input de lista de usernames (de Supabase)
3. Loop: Para cada username:
   a. Execute script Python (BeautifulSoup) OU chame API (Bright Data)
   b. Extraia: últimos 10 posts
   c. Para cada post, extraia: comentários, curtidas, views, data
4. Data Transform: Parse para JSON limpo
5. Supabase Insert: Salve dados brutos em tabela "raw_posts"
6. Error Handler: Retry com backoff
7. Logging: Registre sucesso/falhas
```

**Tabelas Supabase:**
```sql
-- Raw data
CREATE TABLE raw_posts (
  id SERIAL PRIMARY KEY,
  influencer_id UUID,
  post_id TEXT,
  caption TEXT,
  likes INT,
  comments_count INT,
  views INT,
  posted_at TIMESTAMP,
  scraped_at TIMESTAMP,
  raw_data JSONB
);

-- Raw comments
CREATE TABLE raw_comments (
  id SERIAL PRIMARY KEY,
  post_id TEXT,
  comment_text TEXT,
  author_username TEXT,
  likes INT,
  created_at TIMESTAMP,
  raw_data JSONB
);
```

**Melhorias:**
- ✅ Adicione proxies rotativos no N8N para evitar bans
- ✅ Implemente validação de dados (comentários vazios = skip)
- ✅ Use rate limiting (máx 100 perfis/dia inicialmente)

---

### **FASE 3: Processamento com IA (Semana 3)**

#### Passo 3.1: Implementar Análise de Sentimento em N8N
**Workflow N8N: "Analyze Sentiment"**

```
Nodes:
1. Trigger: Raw comments inseridos no Supabase
2. Batch: Processa 50 comentários por vez (eficiência)
3. API Call: Chame modelo de sentimento
   - Opção 1: Hugging Face (free, via API)
     URL: https://api-inference.huggingface.co/models/nlptown/bert-base-multilingual-uncased-sentiment
   - Opção 2: OpenAI (pago, mais preciso)
4. Parse Response: Extraia polaridade (positivo/negativo/neutro) e score (0-1)
5. Supabase Update: Salve resultados na tabela "comment_sentiments"
6. Aggregate: Calcule score médio por post/influencer
```

**Tabelas Supabase:**
```sql
CREATE TABLE comment_sentiments (
  id SERIAL PRIMARY KEY,
  comment_id UUID REFERENCES raw_comments(id),
  sentiment_label TEXT, -- 'positive', 'negative', 'neutral'
  sentiment_score FLOAT, -- 0.0 to 1.0
  confidence FLOAT,
  processed_at TIMESTAMP
);

CREATE TABLE influencer_sentiment_stats (
  id SERIAL PRIMARY KEY,
  influencer_id UUID,
  avg_sentiment_score FLOAT,
  positive_count INT,
  negative_count INT,
  neutral_count INT,
  positive_percentage FLOAT,
  negative_percentage FLOAT,
  neutral_percentage FLOAT,
  trend TEXT, -- 'improving', 'declining', 'stable'
  updated_at TIMESTAMP
);
```

**Melhorias:**
- ✅ Validação de idioma (português/inglês)
- ✅ Detecção de sarcasmo/ironia (com modelos avançados)
- ✅ Cache de resultados para evitar reanálises

---

#### Passo 3.2: Implementar Análise Semântica em N8N
**Workflow N8N: "Analyze Semantics"**

```
Nodes:
1. Trigger: Raw comments + sentimentos já processados
2. Batch: Processa 50 comentários por vez

3. Pré-processamento (Node customizado):
   - Limpeza: remova URLs, emojis, caracteres especiais
   - Tokenização
   - Lematização (spaCy em português)

4. Extração de Entidades (NER):
   - API: Hugging Face ou spaCy
   - Busque: Brands, Produtos, Tópicos, Pessoas
   Exemplo: "Adorei o novo iPhone da Apple!" 
   → Entidades: [Apple (BRAND), iPhone (PRODUCT)]

5. Extração de Tópicos (LDA/BERTopic):
   - Use modelo pre-treinado ou fine-tuned
   - Identifique tópicos como: 'moda', 'sustentabilidade', 'inovação'
   Exemplo: Tópicos: ['tecnologia', 'inovação'] com scores [0.8, 0.6]

6. Embeddings Semânticos (Sentence Transformers):
   - Converta comentário em vetor (384D ou 768D)
   - Armazene no Supabase com pgvector
   - Usado para similaridade depois

7. Supabase Insert: Salve em tabelas "comment_entities", "comment_topics", "comment_embeddings"

8. Aggregate por Influencer: Calcule distribuição de tópicos
```

**Tabelas Supabase:**
```sql
CREATE TABLE comment_entities (
  id SERIAL PRIMARY KEY,
  comment_id UUID REFERENCES raw_comments(id),
  entity_text TEXT,
  entity_type TEXT, -- 'BRAND', 'PRODUCT', 'TOPIC', 'PERSON'
  confidence FLOAT
);

CREATE TABLE comment_topics (
  id SERIAL PRIMARY KEY,
  comment_id UUID REFERENCES raw_comments(id),
  topic_name TEXT,
  topic_score FLOAT, -- 0.0 to 1.0
  topic_id INT
);

CREATE TABLE comment_embeddings (
  id SERIAL PRIMARY KEY,
  comment_id UUID REFERENCES raw_comments(id),
  embedding vector(384), -- ou 768 dependendo do modelo
  model_name TEXT,
  created_at TIMESTAMP
);

CREATE TABLE influencer_topics_distribution (
  id SERIAL PRIMARY KEY,
  influencer_id UUID,
  topic_name TEXT,
  mention_count INT,
  avg_topic_score FLOAT,
  updated_at TIMESTAMP
);
```

**Melhorias:**
- ✅ Fine-tune modelo para português (mais preciso para marca/produtos locais)
- ✅ Detecção de controvérsias (tópicos negativos + sentimento negativo)
- ✅ Análise de coocorrência (ex: "sustentabilidade" geralmente com "positivo"?)

---

### **FASE 4: Base de Dados Estruturada (Semana 4)**

#### Passo 4.1: Modelagem de Dados Completa
**Tabelas principais:**

```sql
-- Influenciadores
CREATE TABLE influencers (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  username TEXT UNIQUE,
  instagram_id TEXT,
  follower_count INT,
  bio TEXT,
  niche TEXT, -- 'moda', 'tech', 'lifestyle', etc
  avg_engagement_rate FLOAT,
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

-- Empresas
CREATE TABLE companies (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name TEXT,
  website TEXT,
  niches TEXT[], -- Array de nichos: ['moda', 'sustentabilidade']
  description TEXT,
  ideal_follower_min INT,
  ideal_follower_max INT,
  preferred_sentiment_min FLOAT DEFAULT 0.6, -- Mínimo 60% positivo
  created_at TIMESTAMP DEFAULT NOW()
);

-- Análises (resultado de sentimento + semântica)
CREATE TABLE analyses (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  influencer_id UUID REFERENCES influencers(id),
  analysis_date DATE,
  
  -- Sentimento
  avg_sentiment_score FLOAT,
  positive_percentage FLOAT,
  negative_percentage FLOAT,
  neutral_percentage FLOAT,
  sentiment_trend TEXT, -- 'improving', 'declining', 'stable'
  
  -- Semântica
  main_topics TEXT[], -- Top 5 tópicos
  top_brands TEXT[], -- Brands mais mencionados
  top_products TEXT[], -- Produtos mais mencionados
  
  -- Engajamento
  total_posts_analyzed INT,
  total_comments_analyzed INT,
  avg_likes_per_post FLOAT,
  avg_engagement_rate FLOAT,
  
  -- Metadata
  processed_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

-- Matches: Influenciador ↔ Campanha
CREATE TABLE influencer_company_matches (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  influencer_id UUID REFERENCES influencers(id),
  company_id UUID REFERENCES companies(id),
  
  -- Scores
  semantic_match_score FLOAT, -- 0-1: similaridade em tópicos
  sentiment_score FLOAT, -- 0-1: qualidade de sentimento
  engagement_score FLOAT, -- 0-1: nível de engajamento
  overall_match_score FLOAT, -- média ponderada
  
  -- Status
  status TEXT DEFAULT 'suggested', -- 'suggested', 'approved', 'rejected', 'active'
  match_reason TEXT, -- Descrição do match
  suggested_improvements TEXT[], -- Sugestões para melhorias
  
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

-- Histórico de análises (para rastrear evolução)
CREATE TABLE analysis_history (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  influencer_id UUID REFERENCES influencers(id),
  analysis_id UUID REFERENCES analyses(id),
  metric_name TEXT, -- 'sentiment_score', 'topic_distribution', etc
  value JSONB,
  recorded_at TIMESTAMP DEFAULT NOW()
);
```

---

### **FASE 5: Geração de Recomendações (Semana 5)**

#### Passo 5.1: Algoritmo de Matching em Supabase
**Função Edge (TypeScript/Node.js):**

```typescript
// Supabase Edge Function: calculate_matches
import { createClient } from "@supabase/supabase-js";

const supabase = createClient(SUPABASE_URL, SUPABASE_KEY);

export async function calculateMatches() {
  // 1. Busque todas as empresas
  const { data: companies } = await supabase
    .from("companies")
    .select("*");

  // 2. Para cada empresa
  for (const company of companies) {
    // 3. Busque influenciadores no nicho
    const { data: influencers } = await supabase
      .from("influencers")
      .select("*, analyses(*)")
      .in("niche", company.niches);

    // 4. Calcule score de match para cada influenciador
    for (const influencer of influencers) {
      const analysis = influencer.analyses[0]; // Última análise

      // Score Semântico (similaridade em tópicos)
      const semanticScore = calculateSemanticSimilarity(
        analysis.main_topics,
        company.niches
      );

      // Score de Sentimento
      const sentimentScore = analysis.avg_sentiment_score;

      // Score de Engajamento
      const engagementScore =
        Math.min(analysis.avg_engagement_rate / 0.05, 1.0) * 0.3; // Normalize

      // Score Geral (ponderado)
      const overallScore =
        semanticScore * 0.4 + sentimentScore * 0.4 + engagementScore * 0.2;

      // 5. Salve match se score > threshold
      if (overallScore > 0.6) {
        await supabase.from("influencer_company_matches").insert({
          influencer_id: influencer.id,
          company_id: company.id,
          semantic_match_score: semanticScore,
          sentiment_score: sentimentScore,
          engagement_score: engagementScore,
          overall_match_score: overallScore,
          match_reason: generateMatchReason(influencer, company),
          suggested_improvements: generateSuggestions(influencer, company),
        });
      }
    }
  }
}

function calculateSemanticSimilarity(
  influencerTopics: string[],
  companyNiches: string[]
): number {
  const intersection = influencerTopics.filter((t) =>
    companyNiches.some(
      (n) =>
        n.toLowerCase().includes(t.toLowerCase()) ||
        t.toLowerCase().includes(n.toLowerCase())
    )
  );
  return Math.min(intersection.length / companyNiches.length, 1.0);
}

function generateMatchReason(influencer: any, company: any): string {
  return `Influenciador ${influencer.username} alinhado com ${company.name} em tópicos: ${influencer.analyses[0].main_topics.join(", ")}`;
}

function generateSuggestions(influencer: any, company: any): string[] {
  const suggestions = [];
  const analysis = influencer.analyses[0];

  if (analysis.avg_sentiment_score < 0.7) {
    suggestions.push(
      "Aumentar conteúdo positivo e engajante com audiência"
    );
  }
  if (analysis.negative_percentage > 0.3) {
    suggestions.push("Reduzir conteúdo controverso ou negativo");
  }
  if (!analysis.main_topics.includes("inovação")) {
    suggestions.push("Incorporar mais conteúdo sobre inovação");
  }

  return suggestions;
}
```

**N8N Workflow: "Run Daily Matching"**
```
1. Trigger: Diário às 6 AM
2. HTTP Call: Execute Supabase Edge Function acima
3. Supabase Query: Busque matches criados hoje
4. Email: Envie notificações a empresas com novos matches
5. Logging: Registre execução
```

---

### **FASE 6: Frontend com Flutterflow (Semana 6)**

#### Passo 6.1: Screens Principais

**Screen 1: Login**
- Email/Senha via Supabase Auth
- Roles: 'company' ou 'influencer'

**Screen 2: Dashboard Empresa**
```
Layout:
├─ Header: Bem-vindo, [Company Name]
├─ KPIs:
│  ├─ Total de Matches Sugeridos: 42
│  ├─ Influenciadores Ativos: 15
│  ├─ Taxa de Engajamento Média: 4.2%
├─ Seção "Recomendações"
│  └─ Cards com influenciadores
│     ├─ Foto + Username
│     ├─ Scores: Overall (8.5/10), Sentimento (9/10), Semântica (8/10)
│     ├─ Tópicos: [moda] [sustentabilidade]
│     ├─ Botões: Ver Perfil | Aprovar | Rejeitar
├─ Filtros Avançados:
│  ├─ Follower Range
│  ├─ Sentimento Mínimo
│  ├─ Tópicos
│  ├─ Taxa de Engajamento
└─ Gráficos:
   ├─ Distribuição de Sentimentos (Pizza)
   ├─ Evolução de Matches (Linha)
```

**Screen 3: Perfil Influenciador (Detalhe)**
```
Layout:
├─ Header: Username + Bio
├─ Estatísticas:
│  ├─ Seguidores
│  ├─ Taxa de Engajamento
│  ├─ Sentimento Geral (Gauge)
│  ├─ Tópicos Semânticos (Word Cloud)
├─ Histórico Temporal:
│  ├─ Gráfico de Sentimento (últimos 30 dias)
│  ├─ Evolução de Tópicos
├─ Matches com Empresas:
│  ├─ Lista de empresas interessadas
│  ├─ Scores detalhados
└─ Sugestões de Melhorias:
   ├─ Lista de recomendações personalizadas
```

**Screen 4: Dashboard Influenciador**
```
Layout:
├─ Métricas Pessoais:
│  ├─ Sentimento Médio
│  ├─ Tópicos Principais
│  ├─ Engajamento Médio
├─ Oportunidades:
│  ├─ Campanhas que combinam
│  ├─ Empresas interessadas
├─ Feedback para Melhorias:
│  ├─ Sugestões personalizadas
│  ├─ Histórico de mudanças
```

#### Passo 6.2: Conexão com Supabase em Flutterflow

```
Setup:
1. Adicione Data Source "Supabase" no Flutterflow
   - URL: [seu-projeto].supabase.co
   - Anon Key: [chave-pública]

2. Query: Busque matches para empresa logada
   SELECT * FROM influencer_company_matches
   WHERE company_id = @current_user_company_id
   ORDER BY overall_match_score DESC

3. Bind data aos widgets (Cards, DataTables, Gráficos)

4. Ações:
   - Botão "Aprovar": UPDATE match.status = 'approved'
   - Botão "Rejeitar": UPDATE match.status = 'rejected'
   - Filtros: Query dinâmica baseado em sliders/dropdowns
```

---

### **FASE 7: Feedback Loop e Refinamento (Semana 7)**

#### Passo 7.1: Sistema de Feedback
**Tabela Supabase:**
```sql
CREATE TABLE user_feedback (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  match_id UUID REFERENCES influencer_company_matches(id),
  user_id UUID, -- empresa ou influenciador
  feedback_type TEXT, -- 'match_useful', 'suggestion_helpful', 'issue'
  rating INT, -- 1-5
  comment TEXT,
  created_at TIMESTAMP DEFAULT NOW()
);
```

**N8N Workflow: "Process Feedback & Refine"**
```
1. Trigger: Nova entrada em user_feedback
2. Analyze: Se feedback negativo, marque match para revisão
3. ML: Use feedback para ajustar pesos do algoritmo de matching
4. Update: Re-calcule scores com novos pesos
5. Notify: Envie insights aos admins
```

---

## 🏗️ Divisão Modular da Solução {#divisão-modular}

| Módulo | Ferramenta | Responsabilidade | Timeline |
|--------|-----------|-----------------|----------|
| **Coleta de Dados** | N8N + Webscraping | Extrair comentários/métricas do Instagram | Semana 2 |
| **Análise de Sentimento** | N8N + Hugging Face/OpenAI | Classificar polaridade emocional | Semana 3 |
| **Análise Semântica** | N8N + spaCy/BERT | Extrair entidades, tópicos, embeddings | Semana 3 |
| **Base de Dados** | Supabase (PostgreSQL + pgvector) | Armazenar dados estruturados + vetores | Semana 4 |
| **Matching & Recomendações** | Supabase Edge Functions | Calcular scores e gerar matches | Semana 5 |
| **Frontend** | Flutterflow | Interface para usuários | Semana 6 |
| **Feedback & Refinamento** | N8N | Processar feedback e melhorar modelo | Semana 7 |

---

## 🔧 Implementação Técnica por Ferramenta {#implementação-técnica}

### **N8N: Workflows Principais**

#### Workflow 1: Daily Instagram Scrape
```json
{
  "name": "Daily Instagram Scrape",
  "trigger": "Schedule (daily at 2 AM)",
  "nodes": [
    {
      "type": "n8n-nodes-base.scheduleTyped",
      "config": { "interval": 1, "unit": "day", "cronExpression": "0 2 * * *" }
    },
    {
      "type": "n8n-nodes-base.executeCommand",
      "config": {
        "command": "python /app/scraper.py --usernames {{from_supabase}}"
      }
    },
    {
      "type": "n8n-nodes-base.supabase",
      "config": {
        "operation": "insert",
        "table": "raw_posts"
      }
    }
  ]
}
```

#### Workflow 2: Analyze Comments (Sentimento + Semântica)
```json
{
  "name": "Analyze Comments",
  "trigger": "Supabase: New raw_comments",
  "nodes": [
    {
      "type": "n8n-nodes-base.supabase",
      "config": {
        "operation": "select",
        "table": "raw_comments",
        "where": "analyzed = false",
        "limit": 50
      }
    },
    {
      "type": "n8n-nodes-base.httpRequest",
      "config": {
        "method": "POST",
        "url": "https://api-inference.huggingface.co/models/nlptown/bert-base-multilingual-uncased-sentiment",
        "body": "{ \"inputs\": {{$node.Supabase.data.comment_text}} }"
      },
      "alias": "Sentiment Analysis"
    },
    {
      "type": "Custom Script: NER + Topics (spaCy)",
      "config": {
        "script": "extract_entities_and_topics.py"
      },
      "alias": "Semantic Analysis"
    },
    {
      "type": "n8n-nodes-base.supabase",
      "config": {
        "operation": "insert",
        "table": "comment_sentiments"
      }
    },
    {
      "type": "n8n-nodes-base.supabase",
      "config": {
        "operation": "insert",
        "table": "comment_entities"
      }
    }
  ]
}
```

---

### **Supabase: Configuração**

#### 1. Extensões Necessárias
```sql
-- Habilitar pgvector para buscas semânticas
CREATE EXTENSION IF NOT EXISTS vector;

-- Habilitar UUID
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Habilitar JSON
CREATE EXTENSION IF NOT EXISTS "hstore";
```

#### 2. Indexes para Performance
```sql
-- Index em sentiment scores
CREATE INDEX idx_comment_sentiments_score 
ON comment_sentiments(sentiment_score DESC);

-- Index em embeddings (para busca semântica)
CREATE INDEX idx_comment_embeddings_vector 
ON comment_embeddings USING ivfflat (embedding vector_cosine_ops);

-- Index em análises por data
CREATE INDEX idx_analyses_influencer_date 
ON analyses(influencer_id, analysis_date DESC);
```

#### 3. Row Level Security (Privacidade)
```sql
-- Empresas veem apenas seus próprios dados
CREATE POLICY "Companies view own matches"
  ON influencer_company_matches
  USING (company_id IN (SELECT id FROM companies WHERE user_id = auth.uid()));

-- Influenciadores veem apenas seus perfis
CREATE POLICY "Influencers view own profile"
  ON analyses
  USING (influencer_id IN (SELECT id FROM influencers WHERE user_id = auth.uid()));

ALTER TABLE influencer_company_matches ENABLE ROW LEVEL SECURITY;
ALTER TABLE analyses ENABLE ROW LEVEL SECURITY;
```

---

### **Flutterflow: Componentes Chave**

#### 1. Custom Component: Sentiment Gauge
```javascript
// Exibe sentimento em gauge visual
function SentimentGauge(sentiment_score) {
  const color = sentiment_score > 0.7 ? 'green' : 
                sentiment_score > 0.4 ? 'yellow' : 'red';
  return `<div style="background: ${color}; width: 100%; padding: 10px;">
    ${(sentiment_score * 100).toFixed(0)}%
  </div>`;
}
```

#### 2. Dynamic Filters
```javascript
// Filtros dinâmicos em Dashboard
function buildQuery(filters) {
  let query = "SELECT * FROM influencer_company_matches WHERE 1=1";
  
  if (filters.min_sentiment) {
    query += ` AND sentiment_score >= ${filters.min_sentiment}`;
  }
  if (filters.topics) {
    query += ` AND main_topics && ARRAY[${filters.topics}]`;
  }
  if (filters.engagement_min) {
    query += ` AND engagement_score >= ${filters.engagement_min}`;
  }
  
  return query;
}
```

#### 3. Real-time Updates
```javascript
// Supabase realtime listener
const subscription = supabase
  .from('influencer_company_matches')
  .on('INSERT', payload => {
    // Novo match criado
    notifyUser(`Novo match: ${payload.new.influencer_id}`);
    refreshMatches();
  })
  .subscribe();
```

---

## 📊 Roadmap de Desenvolvimento {#roadmap-desenvolvimento}

### **Sprint 1 (Semana 1-2): Setup + Coleta**
- [ ] Supabase project criado com schema
- [ ] N8N deployado e credenciais configuradas
- [ ] Flutterflow project criado
- [ ] Workflow de scraping implementado
- [ ] **Entrega:** Sistema coletando dados do Instagram

### **Sprint 2 (Semana 3): Análise IA**
- [ ] Análise de sentimento funcionando
- [ ] Análise semântica (NER + LDA) funcionando
- [ ] Dados sendo inseridos em Supabase
- [ ] **Entrega:** Dados enriquecidos com análises

### **Sprint 3 (Semana 4-5): Backend Inteligente**
- [ ] Algoritmo de matching implementado
- [ ] Edge Functions rodando
- [ ] Matches sendo gerados e salvos
- [ ] **Entrega:** Recomendações funcionando

### **Sprint 4 (Semana 6): Frontend**
- [ ] Dashboards básicas no Flutterflow
- [ ] Autenticação funcionando
- [ ] Listagem de matches
- [ ] **Entrega:** Interface usável para testes

### **Sprint 5 (Semana 7): Refinamento**
- [ ] Feedback loop implementado
- [ ] Melhorias baseadas em feedback
- [ ] Testes end-to-end
- [ ] **Entrega:** Sistema beta pronto

---

## 💡 Melhorias Futuras

### **Curto Prazo (Após MVP)**
- [ ] Integrar com Instagram Graph API (dados oficiais)
- [ ] Dashboard de analytics avançados
- [ ] Export de relatórios (PDF)
- [ ] Notificações via email/SMS

### **Médio Prazo**
- [ ] ML: Predição de engajamento futuro
- [ ] Detecção de fraude (fake followers)
- [ ] Análise de tendências sazonais
- [ ] Integração com plataformas de pagamento

### **Longo Prazo**
- [ ] Marketplace de influenciadores
- [ ] Automação de contratos
- [ ] API pública para terceiros
- [ ] Suporte multi-plataforma (TikTok, YouTube)

---

## 🎯 Métricas de Sucesso

| Métrica | Meta | Medição |
|---------|------|---------|
| Tempo de análise | < 1s por comentário | N8N logs |
| Acurácia de sentimento | > 85% | Validação manual |
| Taxa de match útil | > 70% de aprovações | Feedback do usuário |
| Tempo de resposta API | < 200ms | Flutterflow network |
| Uptime do sistema | > 99.5% | Supabase monitoring |

---

## ⚠️ Considerações Importantes

### **Legal & Ético**
- ✅ Respeite ToS do Instagram (prefira API oficial quando possível)
- ✅ Anonymize dados pessoais (nomes, emails)
- ✅ Cumpra LGPD (direito ao esquecimento)
- ✅ Transparência em processamento de IA

### **Segurança**
- ✅ Criptografe dados sensíveis em repouso
- ✅ Use HTTPS/TLS em trânsito
- ✅ Implemente rate limiting em APIs
- ✅ Audite acessos aos dados

### **Performance**
- ✅ Comece com 100 perfis/dia, escale conforme necessário
- ✅ Use caching para embeddings
- ✅ Batch processing em N8N
- ✅ Optimize queries com indexes

---

## 🚀 Próximos Passos Imediatos

1. **Hoje:** Criar Supabase project + N8N
2. **Amanhã:** Implementar primeiro workflow de scraping
3. **Próxima semana:** Análise de sentimento funcionando
4. **Próximo mês:** Sistema completo em beta

**Questões de clarificação:**
- Qual é seu orçamento mensal estimado para APIs de IA?
- Quantos influenciadores/empresas você quer suportar inicialmente?
- Há preferência por modelos de IA open-source vs. APIs pagas?
- Qual é o idioma prioritário? (PT-BR, EN, multilíngue?)

