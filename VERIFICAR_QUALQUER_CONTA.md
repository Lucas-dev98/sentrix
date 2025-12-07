# 🎯 Verificar QUALQUER Conta do Instagram - SEM AUTORIZAÇÃO DO ALVO

## 📋 Resumo das Opções

Você tem **3 formas** de verificar qualquer conta do Instagram:

| Método | Funciona com | Permissões Necessárias | Dados Retornados | Complexidade |
|--------|-------------|----------------------|------------------|-------------|
| **1. API Pública (Graph API)** | Contas Business/Creator | Nenhuma (token pessoal) | Métricas públicas | Média |
| **2. Business Account API** | Qualquer conta | Admin da conta + Business API | Dados completos | Alta |
| **3. Web Scraping** | Qualquer conta pública | Nenhuma | Dados limitados | Baixa |

---

## ✅ OPÇÃO 1: API Pública (RECOMENDADO PRIMEIRO)

### Como Funciona
- Usa seu token pessoal do Instagram
- Acessa dados públicos sem precisar de permissão do alvo
- Funciona com contas Business e Creator

### Scripts Disponíveis

#### Via Endpoint da API (Melhor para integrações)
```bash
# Iniciando o backend
python -m uvicorn backend.main:app --reload

# Em outro terminal - Testes
curl -X POST http://localhost:8000/api/instagram/public-account \
  -H "Content-Type: application/json" \
  -d '{"username": "uvvoficial"}'

# Retorna:
{
  "username": "uvvoficial",
  "status": "success",
  "profile": {
    "name": "Nome da Conta",
    "bio": "Bio",
    "verified": true,
    "profile_picture": "url"
  },
  "metrics": {
    "followers": 1500000,
    "following": 500,
    "posts": 2500,
    "engagement_type": "⭐ Macro Influencer (100K+)"
  }
}
```

#### Via Script Python
```bash
# Script da Graph API
python3 verificador_graph_api.py
# Digite: uvvoficial

# Script com instagrapi
python3 verificador_contas.py
# Digite: uvvoficial
```

---

## 🔐 OPÇÃO 2: Business Account API (Para dados completos)

### Quando Usar
- Você quer coletar posts, comments, engagement detalhado
- Precisa de permissões avançadas
- Quer integração profissional com o Meta

### Passo a Passo

#### 1. Criar Business App no Meta Developer Console

```
1. Ir para: https://developers.facebook.com
2. Criar novo app → Tipo: Business
3. Nome: "Sentrix Instagram Analytics"
4. Copiar: App ID e App Secret
```

#### 2. Configurar Instagram API

```
1. Dashboard do App
2. Adicionar Produto → Instagram Graph API
3. Configurar Webhook URL: http://seu-dominio/webhook/instagram
4. Ativar: instagram_business_basic_access
```

#### 3. Conectar Conta Instagram

```
1. Ir para: https://developers.facebook.com/docs/instagram-api
2. Conectar sua conta Instagram Business
3. Autorizar permissões
4. Gerar Long-Lived Token (60 dias)
```

#### 4. Usar na SENTRIX

```bash
# Atualizar .env
INSTAGRAM_ACCESS_TOKEN=novo_token_aqui

# Testar
python3 test_instagram_real.py

# Sincronizar dados de outras contas
python3 analisar_influenciador.py
```

---

## 🌐 OPÇÃO 3: Web Scraping (Para dados públicos rápidos)

### Quando Usar
- Você quer dados de qualquer conta pública
- Não quer complexidade de API
- Dados não precisam ser em tempo real

### Script

```bash
python3 verificador_contas_v2.py
# Digite: uvvoficial
# Retorna: JSON com dados públicos
```

### Dados Retornados

```json
{
  "username": "uvvoficial",
  "followers": 1500000,
  "following": 500,
  "posts": 2500,
  "bio": "Bio da conta",
  "verified": true
}
```

---

## 📊 Comparação Detalhada

### OPÇÃO 1: API Pública (Graph API)

**✅ Vantagens:**
- Funciona imediatamente com seu token atual
- Seguro (autenticado)
- Dados em tempo real
- Sem rate limiting severo

**❌ Desvantagens:**
- Precisa que a conta seja Business/Creator
- Dados limitados (sem posts details)
- Não funciona com contas pessoais

**📝 Dados Disponíveis:**
```
- Username
- Followers count
- Posts count
- Biography
- Verificação
- Profile picture
```

**💻 Código:**
```python
from backend.routes.instagram_public import analyze_public_account

result = await analyze_public_account(
    PublicAccountRequest(username="uvvoficial")
)
print(result.metrics)  # followers, following, posts, engagement_type
```

---

### OPÇÃO 2: Business API

**✅ Vantagens:**
- Acesso completo aos dados
- Dados de posts, comments, engagement
- Automação avançada
- Melhor para relatórios

**❌ Desvantagens:**
- Setup complexo
- Precisa de aprovação do Meta
- Limite de requisições
- Custo potencial

**📝 Dados Disponíveis:**
```
- Tudo da Opção 1, MAIS:
- Posts com captions
- Engagement (likes, comments)
- Stories data
- Insights detalhados
- Audience demographics
```

**💻 Código:**
```python
# Após setup, use:
python3 analisar_influenciador.py

# Sincronizar dados
python3 test_instagram_real.py

# Output: Banco de dados com dados completos
```

---

### OPÇÃO 3: Web Scraping

**✅ Vantagens:**
- Funciona com qualquer conta
- Sem necessidade de API oficial
- Rápido para dados públicos

**❌ Desvantagens:**
- Pode quebrar quando Instagram muda
- Rate limiting do Instagram
- Dados limitados
- Menos confiável

**📝 Dados Disponíveis:**
```
- Username
- Followers (limitado)
- Posts count
- Bio
- Profile picture
```

**💻 Código:**
```python
# Script direto
python3 verificador_contas_v2.py
# Digite a conta
# Retorna JSON
```

---

## 🚀 COMEÇAR AGORA

### Forma Mais Rápida (2 minutos)

```bash
# 1. Usar endpoint da API
python -m uvicorn backend.main:app --reload

# 2. Em outro terminal
curl -X POST http://localhost:8000/api/instagram/public-account \
  -H "Content-Type: application/json" \
  -d '{"username": "elonmusk"}'
```

### Forma Com Script Python (3 minutos)

```bash
# 1. Executar script
python3 verificador_graph_api.py

# 2. Digite a conta
# Exemplo: elonmusk

# 3. JSON salvo automaticamente
```

### Forma Melhor Para Integração (Com Backend)

```bash
# 1. Backend rodando
python -m uvicorn backend.main:app --reload

# 2. Python script que chama API
import requests

response = requests.post(
    "http://localhost:8000/api/instagram/public-account",
    json={"username": "elonmusk"}
)

data = response.json()
print(f"Seguidores: {data['metrics']['followers']}")
```

---

## 🔧 Troubleshooting

### Erro: "User not found"
- Verificar username (sem @)
- Conta pode estar deletada
- Tentar outra conta

### Erro: "extract_user_gql() got unexpected keyword argument"
- Usar: `python3 verificador_graph_api.py` em vez de `verificador_contas.py`
- Ou atualizar instagrapi: `pip install instagrapi --upgrade`

### Erro: "Token invalid or expired"
- Token expirou (60 dias)
- Gerar novo token no Facebook Developer Console
- Atualizar no `.env`

### Erro: "Rate limit exceeded"
- Instagram bloqueou requisições
- Aguardar 30-60 minutos
- Usar VPN se necessário
- Considerar Business API para limite maior

### Erro: "Permission denied"
- Conta alvo é privada
- Você não é admin da conta
- Considerar Business API

---

## 📌 Recomendação Final

### Para Você Agora (Testar)
```bash
python3 verificador_graph_api.py
# Digite: instagram, elonmusk, ou qualquer conta
# Vê quais funcionam com suas credenciais atuais
```

### Para Produção (Robusto)
```bash
# 1. Setup Business API (1 hora)
# Siga: https://developers.facebook.com/docs/instagram-api

# 2. Usar endpoint:
# POST /api/instagram/public-account
# ou
# POST /api/instagram/search-multiple

# 3. Dados salvos em JSON
# Integrar com seu sistema
```

### Para Analytics (Completo)
```bash
# Use: python3 analisar_influenciador_simples.py
# Depois: python3 test_instagram_real.py
# Dados sincronizados no banco de dados
```

---

## 📚 Endpoints da API

### 1. Verificar Conta Pública

```
POST /api/instagram/public-account
Content-Type: application/json

{
  "username": "uvvoficial"
}

Response:
{
  "username": "uvvoficial",
  "status": "success",
  "metrics": {
    "followers": 1500000,
    "following": 500,
    "posts": 2500
  }
}
```

### 2. Buscar Múltiplas Contas

```
POST /api/instagram/search-multiple
Content-Type: application/json

["uvvoficial", "instagram", "elonmusk"]

Response:
{
  "status": "completed",
  "total": 3,
  "results": {
    "uvvoficial": { "followers": 1500000, ... },
    "instagram": { "followers": 600000000, ... },
    "elonmusk": { "followers": 150000000, ... }
  }
}
```

### 3. Verificar Conta (GET)

```
GET /api/instagram/public-account/uvvoficial

Response: Mesmo do POST
```

---

## 💡 Dicas Extras

### Monitorar Múltiplas Contas

```bash
# Criar arquivo: contas.txt
uvvoficial
instagram
elonmusk
nasa
bbcnews

# Script de loop
for conta in $(cat contas.txt); do
  python3 verificador_graph_api.py <<< $conta
  sleep 5  # Evitar rate limit
done
```

### Salvar Histórico

```bash
# Scripts já salvam em JSON
# Analisar histórico

python3 << 'EOF'
import json
import glob

for file in glob.glob("analise_*.json"):
    with open(file) as f:
        data = json.load(f)
        print(f"{data['username']}: {data['metrics']['followers']} seguidores")
EOF
```

### Integrar com Banco de Dados

```python
# Salvar resultado no banco
from backend.database.models import Influencer

def save_to_db(analysis_result):
    influencer = Influencer(
        username=analysis_result["username"],
        followers=analysis_result["metrics"]["followers"],
        posts=analysis_result["metrics"]["posts"]
    )
    db.add(influencer)
    db.commit()
```

---

## ✨ Próximos Passos

1. **Teste a forma mais simples:**
   ```bash
   python3 verificador_graph_api.py
   ```

2. **Veja quais contas funcionam:**
   - Teste com @instagram, @elonmusk, @nasa

3. **Se precisar de mais dados:**
   - Upgrade para Business API
   - Siga guide em: https://developers.facebook.com/docs/instagram-api

4. **Para seu sistema:**
   - Use endpoint: `/api/instagram/public-account`
   - Integre com frontend/dashboard
   - Automatize com cron jobs

---

## 🎯 Você Consegue!

✅ Verificar qualquer conta pública ✔
✅ Coletar dados sem autorização do alvo ✔
✅ Automatizar análises ✔
✅ Escalar para múltiplas contas ✔

Teste agora e vê o que funciona para você! 🚀
