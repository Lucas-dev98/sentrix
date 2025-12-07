# 🎫 Gerar Long-Lived Instagram Access Token

**Situação Atual:**
- ✅ App ID: 887533957169287
- ✅ App Secret: 91f281e87f8c6b3adf625fb74ef04631
- ❌ Access Token: Inválido

## 🔑 Passo-a-Passo para Gerar Token Válido

### ⚠️ IMPORTANTE: Gerar USER TOKEN, não APP TOKEN!

### Passo 1: Ir ao Graph API Explorer
```
https://developers.facebook.com/tools/explorer/
```

### Passo 2: Configurar o Explorer CORRETAMENTE
1. **Dropdown "App"** (canto superior direito) → Selecione **"Sentrix"**
2. **IMPORTANTE:** No dropdown logo abaixo "Usuário ou Página", NÃO clique em "Generate Access Token"
   - Ao invés disso, procure por **"@notfre01"** na lista
   - Se não aparecer, clique em **"Add Instagram Account"** e autorize
3. Após selecionar "@notfre01", clique em **"Generate Access Token"** para ESTE usuário

### Passo 3: Copiar Token Temporário (User Token)
- O token gerado **começa com `EAAZ...` ou `EAA...`** 
- Mas é um **User Token** (foi gerado para a conta @notfre01)
- O token é válido por **2 horas**
- Copie ele completamente

### Passo 4: Converter para Long-Lived (60 dias)
Execute este comando no terminal:

```bash
# Substitua SEU_USER_TOKEN pelo token do Passo 3
curl -s "https://graph.instagram.com/access_token?grant_type=ig_refresh_access_token&access_token=SEU_USER_TOKEN" | python3 -m json.tool
```

**A resposta deve começar com `"access_token": "IGAA..."`**

### Passo 5: Copiar Resposta
A resposta será algo como:
```json
{
  "access_token": "IGAA...",
  "token_type": "bearer"
}
```

### Passo 6: Atualizar .env
```bash
# Edite o arquivo .env
INSTAGRAM_ACCESS_TOKEN=IGAA...
```

---

## ⚡ Alternativa: Usar o Script Automático

Se preferir, executei um script que faz quase tudo automaticamente:

```bash
cd /home/lucasbastos/sentrix
source venv/bin/activate
python3 get_instagram_credentials.py
```

---

## ✅ Verificar se Funcionou

```bash
# Terminal 1: Iniciar backend
python -m uvicorn backend.main:app --reload

# Terminal 2: Rodar teste
python3 test_instagram_real.py
```

**Você deve ver:**
```
[STEP 4] Validando Token do Instagram
✓ Token do Instagram é válido!
```

---

## 🆘 Se Ainda Não Funcionar

**Possíveis causas:**
1. Token expirou (2 horas) → Gere um novo
2. Permissões insuficientes → Adicione em "Permissões" do Explorer
3. App não está vinculada à conta @notfre01 → Configure em Instagram Developer Settings

**Permissões Necessárias:**
- [ ] `instagram_business_basic_access`
- [ ] `instagram_business_manage_messages`  
- [ ] `pages_manage_posts`
- [ ] `pages_read_engagement`

---

**Status:** 🔄 Aguardando token válido
