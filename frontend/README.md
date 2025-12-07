# Inbazz Frontend

Frontend moderno para a plataforma Inbazz de análise de influenciadores e campanhas.

## 🚀 Tecnologias

- **React 18+** - Library UI
- **TypeScript** - Type safety
- **Vite** - Build tool ultra-rápido
- **Tailwind CSS** - Styling
- **Recharts** - Gráficos e visualizações
- **Lucide React** - Ícones
- **Axios** - HTTP client

## 📋 Estrutura do Projeto

```
frontend/
├── src/
│   ├── components/
│   │   ├── Sidebar.tsx        # Menu lateral
│   │   ├── Header.tsx         # Cabeçalho com filtros
│   │   ├── CampaignCard.tsx   # Card de campanha
│   │   └── CreatorCard.tsx    # Card de criador
│   ├── pages/
│   │   ├── Dashboard.tsx      # Visão geral
│   │   ├── Campaigns.tsx      # Gerenciamento de campanhas
│   │   ├── Creators.tsx       # Análise de criadores
│   │   ├── Recommendations.tsx # Recomendações IA
│   │   └── Settings.tsx       # Configurações
│   ├── services/
│   │   └── api.ts             # Integração com backend
│   ├── App.tsx                # Componente principal
│   ├── main.tsx               # Entry point
│   └── index.css              # Estilos globais
├── vite.config.ts
├── tailwind.config.js
├── postcss.config.js
├── .env
└── package.json
```

## 🎨 Páginas Implementadas

### 1. Dashboard
- Visão geral das campanhas
- Tabela de campanhas recentes
- Criadores em destaque
- Gráfico de sentimento (Pie Chart)
- Nuvem de palavras-chave

### 2. Campanhas
- Lista completa de campanhas
- CRUD (Criar, Editar, Deletar, Visualizar)
- Filtros por status
- Modal de criação/edição

### 3. Criadores
- Análise de sentimento por criador
- Gráficos de distribuição de sentimento
- Posts com análise individual
- Comparação com marca vs. sem marca

### 4. Recomendações
- Top criadores recomendados
- Estrelas em ascensão
- Alertas de risco

### 5. Configurações
- Perfil da marca
- Preferências de notificação
- Limites de sentimento
- Integrações de plataformas
- Segurança

## 🛠️ Setup

### 1. Instalar dependências
```bash
cd frontend
npm install
```

### 2. Configurar variáveis de ambiente
```bash
cp .env.example .env
# Editar .env com as URLs corretas
```

### 3. Iniciar servidor de desenvolvimento
```bash
npm run dev
```

Acesse em: `http://localhost:5173`

## 🔗 Integração com Backend

A integração com o backend é feita via `src/services/api.ts` usando Axios.

### Endpoints Utilizados

- `GET /health` - Health check
- `GET /status` - Status da API
- `GET /api/instagram/influencer/{username}/real-data` - Dados de influenciador
- `POST /api/instagram/scrape-posts-comments` - Scraping de posts
- `POST /api/instagram/sync/{userId}` - Sincronizar influenciador
- `POST /api/instagram/sync-batch` - Sincronizar em lote

## 🎯 Features

✅ Dashboard interativo  
✅ CRUD de campanhas  
✅ Análise detalhada de criadores  
✅ Gráficos e visualizações  
✅ Recomendações com IA  
✅ Alertas de risco  
✅ Configurações personalizáveis  
✅ Responsivo e moderno  

## 📦 Build para Produção

```bash
npm run build
```

## 🚀 Deployment

Consulte [DEPLOYMENT_GUIDE.md](../DEPLOYMENT_GUIDE.md) para mais informações.
  {
    files: ['**/*.{ts,tsx}'],
    extends: [
      // Other configs...

      // Remove tseslint.configs.recommended and replace with this
      tseslint.configs.recommendedTypeChecked,
      // Alternatively, use this for stricter rules
      tseslint.configs.strictTypeChecked,
      // Optionally, add this for stylistic rules
      tseslint.configs.stylisticTypeChecked,

      // Other configs...
    ],
    languageOptions: {
      parserOptions: {
        project: ['./tsconfig.node.json', './tsconfig.app.json'],
        tsconfigRootDir: import.meta.dirname,
      },
      // other options...
    },
  },
])
```

You can also install [eslint-plugin-react-x](https://github.com/Rel1cx/eslint-react/tree/main/packages/plugins/eslint-plugin-react-x) and [eslint-plugin-react-dom](https://github.com/Rel1cx/eslint-react/tree/main/packages/plugins/eslint-plugin-react-dom) for React-specific lint rules:

```js
// eslint.config.js
import reactX from 'eslint-plugin-react-x'
import reactDom from 'eslint-plugin-react-dom'

export default defineConfig([
  globalIgnores(['dist']),
  {
    files: ['**/*.{ts,tsx}'],
    extends: [
      // Other configs...
      // Enable lint rules for React
      reactX.configs['recommended-typescript'],
      // Enable lint rules for React DOM
      reactDom.configs.recommended,
    ],
    languageOptions: {
      parserOptions: {
        project: ['./tsconfig.node.json', './tsconfig.app.json'],
        tsconfigRootDir: import.meta.dirname,
      },
      // other options...
    },
  },
])
```
