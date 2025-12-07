# 📊 Analisador de Influenciadores - SENTRIX

Sim! Você consegue analisar **qualquer conta pública** do Instagram, como `@uvvoficial`!

## 🎯 3 Formas de Fazer Análise

### 1️⃣ **Análise Rápida (Sem Business API)**

```bash
cd /home/lucasbastos/sentrix
source venv/bin/activate
python3 analisar_influenciador_simples.py
```

**Entrada:** `uvvoficial`

**Resultado:**
- ✅ Gera relatório estruturado
- ✅ Mostra próximos passos
- ✅ Salva em JSON
- ⚠️ Limitado sem Business API

---

### 2️⃣ **Análise Completa (Com Business API)**

Para análise COMPLETA com:
- 📊 Posts e comentários reais
- 💬 Análise de sentimento
- 📈 Métricas de engajamento
- 🏆 Performance de conteúdo

**Passos:**

#### Passo 1: Solicitar Acesso à Conta
Se você quer analisar `@uvvoficial`, você precisa:
- Ser administrador/gerente dessa conta, OU
- Ter permissão do proprietário

#### Passo 2: Configurar Business API

```bash
# 1. Vá para Meta Developer Console
https://developers.facebook.com/docs/instagram-api

# 2. Crie um app com tipo "Business"
# 3. Ative Instagram Graph API

# 4. Conecte a conta Instagram
# Precisará autorizar @uvvoficial

# 5. Gere token com permissões:
instagram_business_basic_access
instagram_business_manage_messages
pages_read_engagement
```

#### Passo 3: Usar o SENTRIX

```bash
# Atualizar .env com novo token
INSTAGRAM_ACCESS_TOKEN=novo_token_aqui
INSTAGRAM_USER_ID=id_da_conta_uvvoficial

# Iniciar backend
python -m uvicorn backend.main:app --reload

# Em outro terminal - Sincronizar
python3 test_instagram_real.py
```

---

### 3️⃣ **Análise de Contas que Você Administra**

Se você tem acesso administrativo a uma conta (ou é proprietário):

```bash
# Terminal 1: Iniciar backend
cd /home/lucasbastos/sentrix
source venv/bin/activate
python -m uvicorn backend.main:app --reload

# Terminal 2: Fazer análise
# Edite o script test_instagram_real.py com o username
# Ou use:
curl -X POST http://localhost:8000/api/instagram/sync/uvvoficial \
  -H "Authorization: Bearer SEU_JWT_TOKEN" \
  -H "Content-Type: application/json"
```

---

## 📝 Exemplo: Analisar @uvvoficial

### Cenário 1: Você é administrador de @uvvoficial
```bash
# Editar .env
INSTAGRAM_USER_ID=<uvvoficial_user_id>
INSTAGRAM_ACCESS_TOKEN=<seu_access_token>

# Executar
python3 test_instagram_real.py
```

**Resultados:**
```
✓ Posts sincronizados: 15
✓ Comentários sincronizados: 120
✓ Análise de sentimento: completa
✓ Relatório gerado
```

---

### Cenário 2: Você quer apenas dados públicos
```bash
# Usar script rápido
python3 analisar_influenciador_simples.py
# Digite: uvvoficial
```

**Resultado:**
- JSON com informações básicas
- Guia para acesso completo

---

## 🔧 Dados que SENTRIX Coleta

Quando você tem acesso completo:

```json
{
  "profile": {
    "username": "uvvoficial",
    "followers": 1234567,
    "following": 890,
    "verified": true
  },
  "posts": [
    {
      "id": "12345",
      "caption": "...",
      "likes": 5000,
      "comments": 450,
      "sentiment": "positive"
    }
  ],
  "analytics": {
    "avg_engagement_rate": "4.2%",
    "best_posting_time": "19:30",
    "top_hashtags": ["moda", "estilo", "look"]
  }
}
```

---

## 🆚 Comparação: Qual Usar?

| Recurso | Rápida | Completa | Administrador |
|---------|--------|----------|---------------|
| Posts | ❌ | ✅ | ✅ |
| Comentários | ❌ | ✅ | ✅ |
| Sentimento | ❌ | ✅ | ✅ |
| Engajamento | ✅ | ✅ | ✅ |
| Tempo | 1 min | 5 min | 3 min |
| Permissões | Nenhuma | Business API | Admin |

---

## ⚙️ Troubleshooting

**"Erro 400: Could not sync profile"**
- Você não é administrador da conta
- Token não tem permissões
- Solução: Use análise rápida ou obtenha permissões

**"Invalid access token"**
- Token expirou
- Token é inválido
- Solução: Gere novo token no Meta Developer Console

**"Rate limit exceeded"**
- Muitas requisições
- Solução: Aguarde 1 hora e tente novamente

---

## 📈 Próximos Passos

### Para Seu Próprio Perfil:
```bash
python3 analisar_qualquer_influenciador.py
```

### Para Contas que Você Manage:
1. Configure Business API
2. Atualize `.env` com token
3. Execute testes

### Para Monitorar Múltiplas Contas:
```bash
# Veja: ROADMAP_N8N_SUPABASE_FLUTTERFLOW.md
# Configurar automação com N8N
```

---

**Resumo:** ✅ Você consegue analisar `@uvvoficial`! A forma mais simples é usar o script `analisar_influenciador_simples.py`. Para análise completa, você precisa de permissões administrativas. 

🚀 Quer começar agora?

```bash
cd /home/lucasbastos/sentrix && source venv/bin/activate && python3 analisar_influenciador_simples.py
```
