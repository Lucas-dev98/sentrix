# 🎬 Guia Completo: Testando com Dados Reais do Instagram

## Fase 0: Pré-requisitos

Você forneceu:
- **App ID:** `4335303270088707`
- **Modo:** Development
- **Empresa:** Sentrix

### O que você ainda precisa:

1. **App Secret** (do Meta Developer Console)
2. **Long-lived Access Token** (válido por 60 dias)
3. **Instagram User ID** (do seu business account)

---

## Fase 1: Obter Credenciais do Instagram

### Passo 1.1: Acessar Meta Developer Console
```
1. Abra https://developers.facebook.com/
2. Faça login com sua conta Meta/Facebook
3. Vá para "Meus Apps" → Selecione seu app "Sentrix"
4. No painel, procure "Configurações" → "Básicas"
```

### Passo 1.2: Copiar App Secret
```
Na página "Básicas", você verá:
- App ID: 4335303270088707 ✓ (já tem)
- App Secret: COPIE ESTE VALOR
```

### Passo 1.3: Gerar Long-lived Access Token
```
1. Na sidebar esquerda, clique em "Ferramentas"
2. Procure por "Graph API Explorer"
3. No topo, à direita, clique em seu perfil
4. Selecione seu Instagram Business Account
5. Na barra de tokens, escolha "Gerar Token de Acesso"
6. Selecione as permissões:
   - instagram_business_basic_access
   - instagram_business_manage_messages
   - pages_manage_posts
   - pages_read_engagement
7. Clique "Gerar"
8. Você receberá um token curto - copie
```

### Passo 1.4: Converter Token Curto em Long-lived
```bash
curl "https://graph.instagram.com/access_token?grant_type=ig_refresh_token&access_token=<SHORT_LIVED_TOKEN>&client_secret=<APP_SECRET>"
```

Resposta:
```json
{
  "access_token": "<LONG_LIVED_TOKEN>",
  "token_type": "bearer"
}
```

### Passo 1.5: Obter seu Instagram User ID
```bash
# Use o token long-lived obtido acima
curl "https://graph.instagram.com/me?fields=id,username,name&access_token=<LONG_LIVED_TOKEN>"
```

Resposta:
```json
{
  "id": "1234567890",
  "username": "seu_usuario",
  "name": "Seu Nome"
}
```

---

## Fase 2: Configurar Credenciais Localmente

### Passo 2.1: Editar `.env`
```bash
# Abra /home/lucasbastos/sentrix/.env
nano .env
```

### Passo 2.2: Atualizar Variáveis
```dotenv
INSTAGRAM_APP_ID=4335303270088707
INSTAGRAM_APP_SECRET=<APP_SECRET_OBTIDO_ACIMA>
INSTAGRAM_ACCESS_TOKEN=<LONG_LIVED_TOKEN_OBTIDO_ACIMA>
INSTAGRAM_USER_ID=<INSTAGRAM_USER_ID_OBTIDO_ACIMA>
```

### Passo 2.3: Verificar Arquivo
```bash
cat .env | grep INSTAGRAM
```

Deve mostrar:
```
INSTAGRAM_APP_ID=4335303270088707
INSTAGRAM_APP_SECRET=<seu_secret>
INSTAGRAM_ACCESS_TOKEN=<seu_token>
INSTAGRAM_USER_ID=<seu_user_id>
```

---

## Fase 3: Iniciar Backend

### Passo 3.1: Garantir Banco de Dados
```bash
# Verificar se PostgreSQL está rodando
docker ps | grep postgres

# Se não estiver, iniciar docker-compose
docker-compose up -d
```

### Passo 3.2: Iniciar FastAPI
```bash
# Do diretório raiz
cd /home/lucasbastos/sentrix

# Ativar venv
source venv/bin/activate

# Instalar dependências (se necessário)
pip install -r requirements.txt

# Iniciar servidor
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Você deve ver:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Passo 3.3: Verificar Saúde
```bash
curl http://localhost:8000/api/health
```

Resposta esperada:
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

---

## Fase 4: Autenticar no Sistema

### Passo 4.1: Criar Usuário (primeira vez)
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "seu_usuario",
    "email": "seu@email.com",
    "password": "senha_segura"
  }'
```

Resposta:
```json
{
  "status": "success",
  "message": "User created successfully"
}
```

### Passo 4.2: Fazer Login
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "seu_usuario",
    "password": "senha_segura"
  }'
```

Resposta:
```json
{
  "access_token": "<JWT_TOKEN>",
  "token_type": "bearer",
  "refresh_token": "<REFRESH_TOKEN>"
}
```

**SALVE O JWT_TOKEN** - você usará em todos os próximos requests!

---

## Fase 5: Testar Sincronização do Instagram

### Passo 5.1: Validar Token Instagram
```bash
TOKEN="<SEU_JWT_TOKEN_AQUI>"

curl -X POST http://localhost:8000/api/instagram/validate-token \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json"
```

Resposta esperada:
```json
{
  "status": "success",
  "token_valid": true,
  "message": "Token is valid"
}
```

### Passo 5.2: Sincronizar seu Instagram Business Account
```bash
TOKEN="<SEU_JWT_TOKEN_AQUI>"
INSTAGRAM_USER_ID="<SEU_INSTAGRAM_USER_ID_AQUI>"

curl -X POST http://localhost:8000/api/instagram/sync/$INSTAGRAM_USER_ID \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "posts_limit": 10,
    "comments_per_post": 20
  }'
```

Resposta esperada:
```json
{
  "status": "success",
  "message": "Successfully synced influencer data",
  "data": {
    "success": true,
    "influencer": {
      "username": "seu_usuario",
      "followers": 1234,
      "following": 567
    },
    "posts_synced": 10,
    "comments_synced": 150
  }
}
```

### Passo 5.3: Verificar Status de Sincronização
```bash
TOKEN="<SEU_JWT_TOKEN_AQUI>"

curl -X GET http://localhost:8000/api/instagram/influencer/seu_usuario/sync-status \
  -H "Authorization: Bearer $TOKEN"
```

Resposta esperada:
```json
{
  "status": "success",
  "sync_status": {
    "username": "seu_usuario",
    "status": "success",
    "last_synced": "2024-01-15T10:35:00Z",
    "data_in_db": {
      "posts": 10,
      "comments": 150
    }
  }
}
```

### Passo 5.4: Recuperar Dados Sincronizados
```bash
TOKEN="<SEU_JWT_TOKEN_AQUI>"

curl -X GET http://localhost:8000/api/instagram/influencer/seu_usuario/real-data \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "include_comments": true
  }'
```

Resposta esperada:
```json
{
  "status": "success",
  "influencer": {
    "id": 1,
    "username": "seu_usuario",
    "followers": 1234,
    "bio": "Bio do seu account",
    "is_verified": false,
    "last_synced": "2024-01-15T10:35:00Z"
  },
  "stats": {
    "total_posts": 10,
    "total_comments": 150
  },
  "posts": [
    {
      "id": 101,
      "caption": "Meu primeiro post...",
      "likes": 256,
      "comments_count": 15,
      "views": 1000,
      "type": "IMAGE",
      "timestamp": "2024-01-14T10:00:00Z",
      "media_url": "https://...",
      "comments": [
        {
          "author": "usuario1",
          "text": "Que legal!",
          "likes": 5,
          "timestamp": "2024-01-14T10:30:00Z"
        }
      ]
    }
  ]
}
```

---

## Fase 6: Sincronizar em Batch (Múltiplos Accounts)

```bash
TOKEN="<SEU_JWT_TOKEN_AQUI>"

curl -X POST http://localhost:8000/api/instagram/sync-batch \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "user_ids": [
      "<INSTAGRAM_USER_ID_1>",
      "<INSTAGRAM_USER_ID_2>",
      "<INSTAGRAM_USER_ID_3>"
    ],
    "posts_limit": 20
  }'
```

Resposta esperada:
```json
{
  "status": "success",
  "message": "Batch sync completed",
  "summary": {
    "total": 3,
    "successful": 3,
    "failed": 0
  },
  "details": [
    {
      "user_id": "id1",
      "success": true,
      "posts_synced": 20,
      "comments_synced": 300
    }
  ]
}
```

---

## Fase 7: Análise de Dados Sincronizados

### Passo 7.1: Análise de Sentimento Automática
Os dados sincronizados são automaticamente analisados! Para ver:

```bash
TOKEN="<SEU_JWT_TOKEN_AQUI>"

curl -X GET http://localhost:8000/api/analysis/influencer/seu_usuario/sentiment \
  -H "Authorization: Bearer $TOKEN"
```

### Passo 7.2: Análise de Engajamento
```bash
TOKEN="<SEU_JWT_TOKEN_AQUI>"

curl -X GET http://localhost:8000/api/analysis/influencer/seu_usuario/engagement \
  -H "Authorization: Bearer $TOKEN"
```

---

## 🐛 Troubleshooting

### Erro: "Token is invalid or expired"
**Solução:**
1. Verifique se o token está no `.env`
2. O token é válido por 60 dias - se expirou, gere um novo
3. Confirme que é um `long-lived token`, não curto

### Erro: "Instagram user not found"
**Solução:**
1. Verifique se o `INSTAGRAM_USER_ID` está correto
2. Confirme que é ID do business account, não perfil pessoal
3. Teste o ID com: `curl https://graph.instagram.com/<ID>?access_token=<TOKEN>`

### Erro: "Database connection failed"
**Solução:**
1. Verifique se PostgreSQL está rodando: `docker ps`
2. Reinicie se necessário: `docker-compose restart postgres`
3. Verifique URL no `.env`: `DATABASE_URL=postgresql://...`

### Erro: "Rate limit exceeded"
**Solução:**
1. Aguarde alguns minutos - limite de 200 requests por hora
2. Aumente o intervalo entre syncs: `sleep 60 && curl ...`

### Erro: "CORS error" no frontend
**Solução:**
Verifique `ALLOWED_ORIGINS` no `.env`:
```dotenv
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000
```

---

## 📊 Fluxo Completo de Teste

```
1. Obter credenciais (Fase 1) ✓
   ↓
2. Configurar .env (Fase 2) ✓
   ↓
3. Iniciar Backend (Fase 3) ✓
   ↓
4. Autenticar (Fase 4) ✓
   ↓
5. Validar token Instagram (Fase 5.1) ✓
   ↓
6. Sincronizar dados (Fase 5.2) ✓
   ↓
7. Verificar dados no BD (Fase 5.3-5.4) ✓
   ↓
8. Análise automática (Fase 7) ✓
```

---

## 📝 Comandos Rápidos (Copy-Paste)

```bash
# Verificar saúde
curl http://localhost:8000/api/health

# Registrar usuário
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "test", "email": "test@test.com", "password": "test123"}'

# Login
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "test", "password": "test123"}'

# Sincronizar (substitua TOKEN e INSTAGRAM_USER_ID)
curl -X POST http://localhost:8000/api/instagram/sync/INSTAGRAM_USER_ID \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json"
```

---

## ✅ Checklist Final

- [ ] App ID: 4335303270088707 confirmado
- [ ] App Secret obtido do Meta Developer Console
- [ ] Long-lived Access Token gerado
- [ ] Instagram User ID obtido
- [ ] `.env` atualizado com todas as credenciais
- [ ] PostgreSQL rodando
- [ ] Backend iniciado com sucesso
- [ ] Usuário criado
- [ ] Login bem-sucedido
- [ ] Token Instagram validado
- [ ] Primeira sincronização concluída
- [ ] Dados visíveis no banco

---

## 🎯 Próximos Passos

Após completar este guia:

1. **Sincronizar múltiplos accounts** (Fase 6)
2. **Configurar webhooks** para atualizações em tempo real
3. **Implementar agendador** (cron) para syncs automáticas a cada 6 horas
4. **Gerar relatórios** de análise dos dados coletados
5. **Integrar com N8N** para automação avançada

---

**Desenvolvido para SENTRIX**
Versão: 1.0.0
Data: Janeiro 2024
