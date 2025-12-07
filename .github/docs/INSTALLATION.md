# 🚀 Guia de Instalação e Setup

## Pré-requisitos

- Python 3.12+
- PostgreSQL 13+
- Redis (opcional, para cache avançado)
- pip ou pip3

---

## 1. Clonar Repositório

```bash
git clone https://github.com/lucas-dev98/sentrix.git
cd sentrix
```

---

## 2. Criar e Ativar Ambiente Virtual

```bash
# Criar venv
python3 -m venv venv

# Ativar (Linux/Mac)
source venv/bin/activate

# Ativar (Windows)
venv\Scripts\activate
```

---

## 3. Instalar Dependências

```bash
# Mínimas (recomendado para começar)
pip install -r requirements.txt

# Dev (com ferramentas extras)
pip install -r requirements-dev.txt
```

---

## 4. Configurar Variáveis de Ambiente

```bash
# Copiar template
cp .env.example .env

# Editar .env
nano .env
```

**Variáveis necessárias:**

```env
# Instagram
INSTAGRAM_ACCESS_TOKEN=seu_token_aqui
INSTAGRAM_USER_ID=seu_user_id

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/sentrix
DATABASE_NAME=sentrix

# API Keys
SECRET_KEY=sua_chave_secreta_aqui

# Environment
ENVIRONMENT=development
DEBUG=true
```

---

## 5. Criar Database

```bash
# Conectar ao PostgreSQL
psql -U postgres

# Dentro do psql
CREATE DATABASE sentrix;
\connect sentrix
```

Ou use o script automatizado:

```bash
python scripts/setup/init_db.py
```

---

## 6. Executar Migrações (se existirem)

```bash
alembic upgrade head
```

---

## 7. Iniciar Backend

```bash
python -m uvicorn backend.main:app --reload
```

Backend estará em: `http://localhost:8000`  
Documentação: `http://localhost:8000/docs`

---

## 8. (Opcional) Testar Web Scraping

```bash
# Método 1: Script direto
python scripts/instagram/scraper_posts_comments.py

# Método 2: Via API
curl -X POST http://localhost:8000/api/instagram/scrape-posts-comments \
  -H "Content-Type: application/json" \
  -d '{"username":"nasa","posts_limit":3}'
```

---

## ✅ Verificação de Setup

```bash
# Testar imports
python -c "from backend.main import app; print('✅ Backend OK')"

# Testar database
python -c "from backend.database.database import SessionLocal; print('✅ DB OK')"

# Testar scraper
python -c "from scripts.instagram.scraper_posts_comments import InstagramPostCommentsScraper; print('✅ Scraper OK')"
```

---

## 🐛 Troubleshooting Instalação

### "ModuleNotFoundError: No module named 'backend'"

```bash
# Adicionar à PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:/path/to/sentrix"

# Ou reiniciar venv
deactivate
source venv/bin/activate
```

### "PostgreSQL connection refused"

```bash
# Verificar se PostgreSQL está rodando
psql -U postgres -c "SELECT 1;"

# Iniciar (Ubuntu)
sudo systemctl start postgresql

# Iniciar (Mac)
brew services start postgresql
```

### "ModuleNotFoundError: No module named 'requests'"

```bash
# Reinstalar requirements
pip install --upgrade -r requirements.txt
```

---

## 📚 Próximos Passos

1. Ler [README.md](../README.md)
2. Explorar [API_REFERENCE.md](API_REFERENCE.md)
3. Executar testes: `pytest tests/`
4. Verificar exemplos em `scripts/`

---

**Sucesso!** 🎉 Sistema pronto para usar.
