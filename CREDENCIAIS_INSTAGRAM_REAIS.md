# 🔐 Credenciais do Instagram - Próximos Passos

## ✅ Dados Confirmados

| Campo | Valor |
|-------|-------|
| **Instagram Username** | `@notfre01` |
| **Instagram User ID** | `17841479270734444` |
| **Account Owner** | Sentrix |
| **App ID** | 4335303270088707 |
| **App Mode** | Desenvolvimento |
| **Status** | ✅ Configurado no `.env` |

---

## ⏳ Dados Ainda Necessários (2)

Para completar a integração e testar com dados reais, você precisa de:

### 1️⃣ App Secret

**Local:** Meta Developer Console
- URL: https://developers.facebook.com/
- Passos:
  1. Login com sua conta Meta
  2. Ir para "Meus Apps"
  3. Selecionar app "Sentrix" (ID: 4335303270088707)
  4. Clique em "Configurações" → "Básicas"
  5. Role para baixo e encontre "App Secret"
  6. **Copie o valor** (algo como: `a1b2c3d4e5f6g7h8i9j0...`)

**Onde adicionar:**
```bash
# No arquivo .env:
INSTAGRAM_APP_SECRET=<COLE_AQUI_O_APP_SECRET>
```

### 2️⃣ Long-lived Access Token

**Local:** Graph API Explorer ou Meta App Dashboard
- URL: https://developers.facebook.com/apps/4335303270088707/settings/basic/
- Passos:
  1. No dashboard do app, vá para "Ferramentas"
  2. Procure por "Graph API Explorer"
  3. Selecione seu business account Instagram
  4. Clique em "Gerar Token de Acesso"
  5. Escolha as permissões necessárias
  6. **Copie o token** (será um string longo de 100+ caracteres)

**Alternativa - API Call:**
```bash
curl "https://graph.instagram.com/access_token?grant_type=ig_refresh_token&access_token=<TOKEN_CURTO>&client_secret=<APP_SECRET>"
```

**Onde adicionar:**
```bash
# No arquivo .env:
INSTAGRAM_ACCESS_TOKEN=<COLE_AQUI_O_LONG_LIVED_TOKEN>
```

---

## 📋 Checklist de Obtenção

```
[ ] 1. Obter App Secret do Meta Developer Console
    └─ Valor: _____________________________________
    
[ ] 2. Obter Long-lived Access Token
    └─ Valor: _____________________________________
    
[ ] 3. Adicionar ambos ao arquivo .env
    
[ ] 4. Testar validação de credenciais
    └─ Comando: curl -X POST http://localhost:8000/api/instagram/validate-token \
                  -H "Authorization: Bearer JWT_TOKEN"
    
[ ] 5. Sincronizar dados reais
    └─ Comando: python test_instagram_real.py
```

---

## 🚀 Após Obter as Credenciais

### 1. Adicionar ao `.env`
```bash
nano .env

# Localizar estas linhas:
INSTAGRAM_APP_SECRET=<PENDENTE - Obter do Meta Developer Console>
INSTAGRAM_ACCESS_TOKEN=<PENDENTE - Obter do Graph API Explorer>

# Substituir por seus valores reais:
INSTAGRAM_APP_SECRET=seu_app_secret_aqui
INSTAGRAM_ACCESS_TOKEN=seu_token_aqui
```

### 2. Iniciar Backend
```bash
cd /home/lucasbastos/sentrix
source venv/bin/activate
python -m uvicorn backend.main:app --reload
```

### 3. Testar Credenciais
```bash
# Em outro terminal:
python test_instagram_real.py

# Ou manualmente:
curl -X POST http://localhost:8000/api/instagram/validate-token \
  -H "Authorization: Bearer <JWT_TOKEN>" \
  -H "Content-Type: application/json"
```

### 4. Sincronizar Dados
```bash
curl -X POST http://localhost:8000/api/instagram/sync/17841479270734444 \
  -H "Authorization: Bearer <JWT_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "posts_limit": 10,
    "comments_per_post": 20
  }'
```

---

## 📚 Documentação de Referência

Leia os guias completos para detalhes:

1. **GUIA_INSTAGRAM_REAL.md** - Fase 1 (Obtenção de Credenciais)
   - Instruções visuais passo-a-passo
   - Screenshots (se aplicável)
   - Troubleshooting

2. **START_HERE_INSTAGRAM_REAL.md** - Visão Geral
   - Fluxo completo
   - Checklist

3. **ESTRUTURA_INSTAGRAM_REAL.md** - Arquitetura
   - Como o sistema funciona
   - Componentes integrados

---

## ⚠️ Pontos Importantes

- ✅ **App Secret é sensível** - Nunca publique em repositórios públicos
- ✅ **Token expira em 60 dias** - Será necessário renovar periodicamente
- ✅ **Permissions necessárias:**
  - `instagram_business_basic_access`
  - `instagram_business_manage_messages`
  - `pages_manage_posts`
  - `pages_read_engagement`

---

## 🎯 Status Atual

```
✅ App ID             = 4335303270088707
✅ Instagram User ID  = 17841479270734444
✅ Instagram Username = @notfre01
✅ Account Owner      = Sentrix
✅ Backend Code       = Pronto
✅ Database          = Pronto
✅ APIs              = Pronto
✅ Testes            = Pronto

⏳ App Secret        = PENDENTE
⏳ Access Token      = PENDENTE
```

---

## 📞 Próximas Ações

Quando você tiver os 2 valores restantes:

1. **Me avise** com:
   - ✅ App Secret obtido
   - ✅ Long-lived Token obtido

2. Eu vou:
   - Adicionar ao `.env`
   - Testar credenciais
   - Sincronizar dados reais
   - Gerar relatório com dados coletados

---

**SENTRIX - Instagram Integration**
**Versão:** 1.0.0
**Status:** 🟡 Aguardando Credenciais (2/4 obtidas)
