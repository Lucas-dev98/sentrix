# 🔐 Guia Visual: Obter App Secret e Access Token

## 🎯 O Que Você Vai Fazer

Você vai obter 2 valores do Meta Developer Console para autenticar com o Instagram.

**Tempo estimado:** 10 minutos
**Dificuldade:** Fácil

---

## 📋 Pré-Requisitos

✅ Conta Meta/Facebook (já tem)
✅ App "Sentrix" criado (ID: 4335303270088707) (já tem)
✅ Acesso ao Instagram Business Account (@notfre01) (já tem)

---

## 🚀 Início Rápido

### Opção 1: Script Interativo (RECOMENDADO)

```bash
cd /home/lucasbastos/sentrix
python get_instagram_credentials.py
```

O script vai:
1. Guiar você passo-a-passo
2. Pedir para colar os 2 valores
3. Salvar automaticamente no `.env`
4. Mostrar próximos passos

**Tempo:** 5 minutos ⚡

---

### Opção 2: Manual (Se preferir)

Siga as instruções abaixo manualmente.

---

## 📖 Guia Manual Passo-a-Passo

### PASSO 1️⃣: Obter App Secret

#### 1.1 - Acessar Meta Developer Console
```
URL: https://developers.facebook.com/
```

**Seu navegador deve abrir isto:**
```
┌─────────────────────────────────────────────────────┐
│ 👉 Meus Apps  (botão no canto superior direito)      │
│                                                     │
│ [Notificações] [Configurações] [Meus Apps] ▼      │
└─────────────────────────────────────────────────────┘
```

#### 1.2 - Selecionar App Sentrix
```
Clique em "Meus Apps"
        ↓
Você verá uma lista de apps
        ↓
Procure por: "Sentrix" (ID: 4335303270088707)
        ↓
Clique nele
```

**Você verá:**
```
┌─────────────────────────────────────────────────────┐
│ SENTRIX                                             │
│                                                     │
│ Dashboard | Configurações | Roles | ...            │
│                                                     │
│ Aplicativo em desenvolvimento                       │
│ ID do App: 4335303270088707                         │
└─────────────────────────────────────────────────────┘
```

#### 1.3 - Acessar Configurações Básicas
```
1. Clique em "Configurações" (na sidebar esquerda)
        ↓
2. Clique em "Básicas"
```

**Você verá um formulário com:**
```
┌─────────────────────────────────────────────────────┐
│ Informações do Aplicativo                           │
│                                                     │
│ Nome do Aplicativo:     SENTRIX                     │
│ ID do App:              4335303270088707           │
│ App Secret:             [CLIQUE PARA REVELAR]    ◀️ │
│ ...                                                 │
└─────────────────────────────────────────────────────┘
```

#### 1.4 - Copiar App Secret
```
1. Procure por "App Secret"
2. Haverá um botão ou ícone de "Mostrar" 👁️
3. Clique para revelar o valor
4. Clique no ícone de "Copiar" 📋
5. O valor será copiado para sua área de transferência

Exemplo de como parece:
   a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0

Você será redirecionado para confirmar seu login
```

✅ **App Secret obtido!**

---

### PASSO 2️⃣: Obter Long-lived Access Token

#### 2.1 - Acessar Graph API Explorer
```
URL: https://developers.facebook.com/tools/explorer
```

**Ou acesse via seu app:**
```
1. Vá para seu app Sentrix
2. Na sidebar esquerda: "Ferramentas"
        ↓
3. Procure por "Graph API Explorer"
        ↓
4. Clique nele
```

#### 2.2 - Selecionar Conta Instagram
```
Você verá uma interface com:

┌─────────────────────────────────────────────────────┐
│ [v] Graph API Versão  [v] GET                       │
│                                                     │
│ [TEXTO DE BUSCA] ← Clique aqui                      │
│                                                     │
│ ↓ Você verá suas contas disponíveis:               │
│   • Seu Perfil Pessoal                             │
│   • Instagram Business Account (@notfre01)  ← Este │
│   • Páginas Facebook                               │
└─────────────────────────────────────────────────────┘
```

**Selecione:**
```
Instagram Business Account (@notfre01)
```

#### 2.3 - Gerar Token
```
1. Clique em "Get Token" (botão no topo)
        ↓
2. Selecione "Get User Access Token"
        ↓
3. Uma janela abrirá com permissões

Você DEVE selecionar:
  ✓ instagram_business_basic_access
  ✓ instagram_business_manage_messages
  ✓ pages_manage_posts
  ✓ pages_read_engagement
  
Clique em "Gerar" ou "Generate"
```

#### 2.4 - Confirmar e Copiar Token
```
1. Uma janela de login do Instagram abrirá
2. Confirme sua identidade (código enviado por SMS ou email)
3. Clique em "Confirmar"
        ↓
4. Você voltará ao Graph API Explorer
5. O token será exibido no topo

Você verá algo como:
┌─────────────────────────────────────────────────────┐
│ [IGAxxxxxxxxxxxxxxxxxx...xxxxxxxxxxxxxxxxxxxxx...] │
│                                         [Copiar]   │
└─────────────────────────────────────────────────────┘

5. Clique em [Copiar]
6. O token estará na sua área de transferência
```

✅ **Access Token obtido!**

---

## 💾 Salvar as Credenciais

### Opção 1: Usar Script (Automático)
```bash
python get_instagram_credentials.py
```
O script vai:
1. Pedir para colar o App Secret
2. Pedir para colar o Access Token
3. Salvar tudo no `.env` automaticamente

### Opção 2: Manual

#### 2a. Editar `.env`
```bash
nano .env
```

#### 2b. Localizar estas linhas
```dotenv
INSTAGRAM_APP_SECRET=<PENDENTE - Obter do Meta Developer Console>
INSTAGRAM_ACCESS_TOKEN=<PENDENTE - Obter do Graph API Explorer>
```

#### 2c. Substituir pelos valores reais
```dotenv
INSTAGRAM_APP_SECRET=a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6
INSTAGRAM_ACCESS_TOKEN=IGAxxxxxxxxxxxxxxxxxx...xxxxxxxxxxxxxxxxxxxxx
```

#### 2d. Salvar
```
Pressione: Ctrl+O
Pressione: Enter
Pressione: Ctrl+X
```

✅ **Credenciais salvas!**

---

## 🧪 Testar Credenciais

### Teste 1: Validar Token
```bash
# Iniciar backend em um terminal
python -m uvicorn backend.main:app --reload

# Em outro terminal:
python test_instagram_real.py
```

Você verá:
```
✅ API está rodando
✅ Usuário registrado
✅ Login bem-sucedido
✅ Token Instagram é válido!
✅ Sincronização iniciada
✅ Dados recuperados com sucesso
```

### Teste 2: Sincronizar Dados
```bash
# Após testes OK, sincronize dados reais
curl -X POST http://localhost:8000/api/instagram/sync/17841479270734444 \
  -H "Authorization: Bearer <JWT_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"posts_limit": 10}'
```

---

## ⚠️ Problemas Comuns

### "App Secret não aparece"
```
Solução:
1. Verifique se está no app Sentrix (não em outro)
2. Clique em "Mostrar" para revelar o valor
3. Se ainda não aparecer, gere um novo secret em:
   Configurações → Avançadas → Regenerar App Secret
```

### "Não consigo gerar o token"
```
Solução:
1. Verifique se está logado na sua conta Meta
2. Verifique se a conta Instagram está vinculada ao app
3. Permissões podem estar restritas - peça ao proprietário do app
```

### "Token inválido ao sincronizar"
```
Solução:
1. Verifique se copiou o token completo (é MUITO longo)
2. Tokens expiram em 60 dias - gere um novo se for antigo
3. Certifique-se de que é long-lived (não short-lived)
```

### "Sincronização falha com 'User not found'"
```
Solução:
1. Verifique se o User ID está correto: 17841479270734444
2. Se mudar de account, obtenha o novo User ID
3. O account precisa ser Business, não pessoal
```

---

## 📊 Checklist Final

```
[ ] App Secret obtido do Meta Developer Console
    └─ Valor copiado para área de transferência
    
[ ] Long-lived Access Token obtido
    └─ Valor copiado para área de transferência
    
[ ] Ambos salvos no .env
    └─ Usando script OU manualmente
    
[ ] Credenciais validadas
    └─ python test_instagram_real.py passou
    
[ ] Sincronização funcionando
    └─ Dados do @notfre01 em seu banco de dados
```

---

## 🎊 Resultado Final

Após completar tudo, você terá:

✅ Sistema conectado ao seu Instagram @notfre01
✅ Dados sincronizados: posts, comentários, análises
✅ API funcionando e autenticada
✅ Análise automática de sentimento
✅ Métricas de engajamento
✅ Tudo em seu banco de dados PostgreSQL

---

## 🚀 Próximos Passos

1. **Sincronizar múltiplos accounts**
2. **Configurar webhooks** para atualizações em tempo real
3. **Agendador automático** de syncs (cron jobs)
4. **Dashboard** para visualizar dados
5. **Integração N8N** para automação avançada

---

**SENTRIX v1.0.0 - Production Ready**
**Versão:** 1.0.0
**Última atualização:** dezembro/2025

Boa sorte! 🍀
