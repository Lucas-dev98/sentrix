# Integração com Instagram Real - Guia Completo

## 📊 1. ANÁLISE ATUAL vs INSTAGRAM API

### O que temos agora:

```python
# backend/database/models.py

class Influencer(Base):
    username: str                 # ✅ Instagram fornece
    followers: int               # ✅ Instagram fornece
    following: int               # ✅ Instagram fornece
    is_verified: bool            # ✅ Instagram fornece
    bio: str                     # ✅ Instagram fornece
    profile_pic_url: str         # ✅ Instagram fornece

class Post(Base):
    caption: str                 # ✅ Instagram fornece
    likes_count: int            # ✅ Instagram fornece
    comments_count: int         # ✅ Instagram fornece
    views_count: int            # ✅ Instagram fornece (reels)
    timestamp: datetime         # ✅ Instagram fornece
    media_url: str              # ✅ Instagram fornece

class Comment(Base):
    text: str                   # ✅ Instagram fornece
    author: str                 # ✅ Instagram fornece
    likes_count: int           # ✅ Instagram fornece
    timestamp: datetime        # ✅ Instagram fornece
```

### O que Instagram fornece:

**Graph API (Public Endpoints)**:
- ✅ Dados públicos (sem permissão do usuário)
- ✅ Perfil, posts, comments públicos
- ✅ Engagement metrics
- ❌ DMs, dados privados
- ❌ Histórico de posts deletados

---

## 🔑 2. CONFIGURAÇÃO INSTAGRAM GRAPH API

### 2.1 Criar App no Facebook Developers

```
1. Acesse: https://developers.facebook.com
2. Create App → Business → Next
3. Nome: "SENTRIX Influencer Analysis"
4. Categoria: Content & Publishing
5. Adicionar produtos: Instagram Graph API
```

### 2.2 Obter Credenciais

```
App ID:        <seu_app_id>
App Secret:    <seu_app_secret>
Access Token:  <seu_token_longo>
```

### 2.3 Arquivo `.env`

```bash
# Instagram Configuration
INSTAGRAM_APP_ID=<seu_app_id>
INSTAGRAM_APP_SECRET=<seu_app_secret>
INSTAGRAM_ACCESS_TOKEN=<seu_token>
INSTAGRAM_BUSINESS_ACCOUNT_ID=<id_da_conta>

# API Endpoints
INSTAGRAM_API_URL=https://graph.instagram.com/v18.0
INSTAGRAM_GRAPH_API_URL=https://api.instagram.com/v18.0

# Rate limiting
INSTAGRAM_RATE_LIMIT=200  # requests per hour
INSTAGRAM_REQUEST_TIMEOUT=30  # seconds
```

---

## 🔗 3. ESTRUTURA DE INTEGRAÇÃO

### 3.1 Novo arquivo: `backend/services/instagram_api.py`

```python
"""
Instagram Graph API Integration
Acessa dados reais do Instagram
"""

import requests
from typing import Optional, Dict, List
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class InstagramGraphAPI:
    """Conecta com Instagram Graph API"""
    
    def __init__(self, access_token: str):
        self.access_token = access_token
        self.base_url = "https://graph.instagram.com/v18.0"
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {access_token}"
        })
    
    # ========================================================================
    # BUSCAR INFLUENCER
    # ========================================================================
    
    def get_influencer_by_username(
        self,
        username: str,
        fields: List[str] = None
    ) -> Optional[Dict]:
        """
        Buscar dados do influencer por username
        
        Args:
            username: @username do Instagram
            fields: campos a retornar
            
        Returns:
            Dados do influencer ou None
        """
        if fields is None:
            fields = [
                "id",
                "username",
                "name",
                "biography",
                "followers_count",
                "follows_count",
                "ig_id",
                "profile_picture_url",
                "website",
                "ig_business_account_id"
            ]
        
        params = {"fields": ",".join(fields)}
        
        try:
            # Buscar ID pelo username
            response = self.session.get(
                f"{self.base_url}/ig_hashtag_search",
                params={"user_id": username, "fields": "id"}
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Error fetching influencer: {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Exception in get_influencer: {e}")
            return None
    
    # ========================================================================
    # BUSCAR POSTS
    # ========================================================================
    
    def get_influencer_posts(
        self,
        user_id: str,
        limit: int = 10
    ) -> List[Dict]:
        """
        Buscar posts do influencer
        
        Args:
            user_id: ID do usuário no Instagram
            limit: número de posts (max 50)
            
        Returns:
            Lista de posts
        """
        posts = []
        
        params = {
            "fields": "id,caption,media_type,media_url,timestamp,like_count,comments_count",
            "limit": min(limit, 50)
        }
        
        try:
            response = self.session.get(
                f"{self.base_url}/{user_id}/media",
                params=params
            )
            
            if response.status_code == 200:
                posts = response.json().get("data", [])
                
            return posts
            
        except Exception as e:
            logger.error(f"Exception in get_posts: {e}")
            return []
    
    # ========================================================================
    # BUSCAR COMMENTS
    # ========================================================================
    
    def get_post_comments(
        self,
        post_id: str,
        limit: int = 50
    ) -> List[Dict]:
        """
        Buscar comentários de um post
        
        Args:
            post_id: ID do post
            limit: número de comentários
            
        Returns:
            Lista de comentários
        """
        comments = []
        
        params = {
            "fields": "id,text,timestamp,from.fields(id,username),hidden,like_count",
            "limit": min(limit, 50)
        }
        
        try:
            response = self.session.get(
                f"{self.base_url}/{post_id}/comments",
                params=params
            )
            
            if response.status_code == 200:
                comments = response.json().get("data", [])
                
            return comments
            
        except Exception as e:
            logger.error(f"Exception in get_comments: {e}")
            return []
    
    # ========================================================================
    # BUSCAR HASHTAGS
    # ========================================================================
    
    def get_hashtag_recent_media(
        self,
        hashtag_id: str,
        limit: int = 20
    ) -> List[Dict]:
        """
        Buscar posts recentes de uma hashtag
        
        Args:
            hashtag_id: ID da hashtag
            limit: número de posts
            
        Returns:
            Lista de posts
        """
        params = {
            "fields": "id,caption,media_type,media_url,timestamp,like_count",
            "limit": min(limit, 50)
        }
        
        try:
            response = self.session.get(
                f"{self.base_url}/{hashtag_id}/recent_media",
                params=params
            )
            
            if response.status_code == 200:
                return response.json().get("data", [])
            else:
                return []
                
        except Exception as e:
            logger.error(f"Exception in get_hashtag_media: {e}")
            return []
    
    # ========================================================================
    # BUSCAR INSIGHTS (Business Accounts)
    # ========================================================================
    
    def get_user_insights(self, user_id: str) -> Dict:
        """
        Buscar insights de um usuário (se tiver business account)
        
        Args:
            user_id: ID do usuário
            
        Returns:
            Dicionário com insights
        """
        params = {
            "fields": "impressions,reach,follower_growth,profile_views,website_clicks"
        }
        
        try:
            response = self.session.get(
                f"{self.base_url}/{user_id}/insights",
                params=params
            )
            
            if response.status_code == 200:
                return response.json().get("data", {})
            else:
                return {}
                
        except Exception as e:
            logger.error(f"Exception in get_insights: {e}")
            return {}
```

### 3.2 Novo arquivo: `backend/services/instagram_data_sync.py`

```python
"""
Instagram Data Synchronization Service
Sincroniza dados reais do Instagram com o banco de dados
"""

from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional, List
import logging

from backend.database.models import Influencer, Post, Comment
from backend.services.instagram_api import InstagramGraphAPI
from backend.config import settings

logger = logging.getLogger(__name__)


class InstagramDataSync:
    """Sincroniza dados do Instagram com o banco de dados"""
    
    def __init__(self, db: Session):
        self.db = db
        self.api = InstagramGraphAPI(settings.INSTAGRAM_ACCESS_TOKEN)
    
    # ========================================================================
    # SINCRONIZAR INFLUENCER
    # ========================================================================
    
    def sync_influencer(self, username: str) -> Optional[Influencer]:
        """
        Sincronizar dados do influencer do Instagram
        
        Args:
            username: @username do Instagram
            
        Returns:
            Objeto Influencer atualizado
        """
        try:
            # Buscar dados do Instagram
            ig_data = self.api.get_influencer_by_username(username)
            
            if not ig_data:
                logger.error(f"Could not fetch data for {username}")
                return None
            
            # Verificar se já existe no banco
            influencer = self.db.query(Influencer).filter(
                Influencer.username == username
            ).first()
            
            if not influencer:
                influencer = Influencer(username=username)
            
            # Atualizar dados
            influencer.followers = ig_data.get("followers_count", 0)
            influencer.following = ig_data.get("follows_count", 0)
            influencer.bio = ig_data.get("biography", "")
            influencer.profile_pic_url = ig_data.get("profile_picture_url", "")
            influencer.is_verified = ig_data.get("is_verified", False)
            influencer.updated_at = datetime.utcnow()
            
            # Salvar
            self.db.add(influencer)
            self.db.commit()
            self.db.refresh(influencer)
            
            logger.info(f"✅ Synced influencer: {username} ({influencer.followers} followers)")
            
            return influencer
            
        except Exception as e:
            logger.error(f"Error syncing influencer {username}: {e}")
            return None
    
    # ========================================================================
    # SINCRONIZAR POSTS
    # ========================================================================
    
    def sync_influencer_posts(
        self,
        influencer_id: str,
        limit: int = 20
    ) -> int:
        """
        Sincronizar posts do influencer
        
        Args:
            influencer_id: ID do influencer no banco
            limit: número de posts a sincronizar
            
        Returns:
            Número de posts sincronizados
        """
        try:
            # Buscar influencer
            influencer = self.db.query(Influencer).filter(
                Influencer.id == influencer_id
            ).first()
            
            if not influencer:
                return 0
            
            # Buscar posts do Instagram
            ig_posts = self.api.get_influencer_posts(influencer.username, limit)
            
            synced_count = 0
            
            for ig_post in ig_posts:
                # Verificar se post já existe
                post = self.db.query(Post).filter(
                    Post.instagram_id == ig_post["id"]
                ).first()
                
                if not post:
                    post = Post(
                        influencer_id=influencer_id,
                        instagram_id=ig_post["id"]
                    )
                
                # Atualizar dados
                post.caption = ig_post.get("caption", "")
                post.likes_count = ig_post.get("like_count", 0)
                post.comments_count = ig_post.get("comments_count", 0)
                post.media_url = ig_post.get("media_url", "")
                post.timestamp = datetime.fromisoformat(
                    ig_post.get("timestamp", datetime.utcnow().isoformat())
                )
                
                self.db.add(post)
                synced_count += 1
            
            self.db.commit()
            logger.info(f"✅ Synced {synced_count} posts for {influencer.username}")
            
            return synced_count
            
        except Exception as e:
            logger.error(f"Error syncing posts: {e}")
            return 0
    
    # ========================================================================
    # SINCRONIZAR COMENTÁRIOS
    # ========================================================================
    
    def sync_post_comments(self, post_id: str, limit: int = 50) -> int:
        """
        Sincronizar comentários de um post
        
        Args:
            post_id: ID do post no banco
            limit: número de comentários
            
        Returns:
            Número de comentários sincronizados
        """
        try:
            # Buscar post
            post = self.db.query(Post).filter(
                Post.id == post_id
            ).first()
            
            if not post or not post.instagram_id:
                return 0
            
            # Buscar comentários
            ig_comments = self.api.get_post_comments(post.instagram_id, limit)
            
            synced_count = 0
            
            for ig_comment in ig_comments:
                # Verificar se comentário já existe
                comment = self.db.query(Comment).filter(
                    Comment.instagram_id == ig_comment["id"]
                ).first()
                
                if not comment:
                    comment = Comment(
                        post_id=post_id,
                        instagram_id=ig_comment["id"]
                    )
                
                # Atualizar dados
                comment.text = ig_comment.get("text", "")
                comment.author = ig_comment.get("from", {}).get("username", "unknown")
                comment.likes_count = ig_comment.get("like_count", 0)
                comment.timestamp = datetime.fromisoformat(
                    ig_comment.get("timestamp", datetime.utcnow().isoformat())
                )
                
                self.db.add(comment)
                synced_count += 1
            
            self.db.commit()
            logger.info(f"✅ Synced {synced_count} comments for post {post_id}")
            
            return synced_count
            
        except Exception as e:
            logger.error(f"Error syncing comments: {e}")
            return 0
    
    # ========================================================================
    # SINCRONIZAÇÃO COMPLETA
    # ========================================================================
    
    def sync_complete_influencer(self, username: str) -> Dict:
        """
        Sincronizar tudo para um influencer (perfil + posts + comments)
        
        Args:
            username: @username do Instagram
            
        Returns:
            Dicionário com resultados
        """
        try:
            # 1. Sincronizar perfil
            influencer = self.sync_influencer(username)
            if not influencer:
                return {"success": False, "error": "Could not sync profile"}
            
            # 2. Sincronizar posts
            posts_synced = self.sync_influencer_posts(influencer.id, limit=10)
            
            # 3. Sincronizar comentários
            comments_synced = 0
            posts = self.db.query(Post).filter(
                Post.influencer_id == influencer.id
            ).all()
            
            for post in posts:
                comments_synced += self.sync_post_comments(post.id, limit=20)
            
            return {
                "success": True,
                "influencer": {
                    "id": influencer.id,
                    "username": influencer.username,
                    "followers": influencer.followers
                },
                "posts_synced": posts_synced,
                "comments_synced": comments_synced,
                "total_items": posts_synced + comments_synced
            }
            
        except Exception as e:
            logger.error(f"Error in complete sync: {e}")
            return {"success": False, "error": str(e)}
```

---

## 📱 4. ADAPTAÇÃO DOS MODELS

### Adicionar campos do Instagram aos models:

```python
# backend/database/models.py - adicionar a Influencer

from sqlalchemy import Column, String

class Influencer(Base):
    __tablename__ = "influencers"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # Campos existentes
    username = Column(String(255), unique=True, nullable=False, index=True)
    followers = Column(Integer, nullable=True)
    following = Column(Integer, nullable=True)
    is_verified = Column(Boolean, default=False)
    bio = Column(Text, nullable=True)
    profile_pic_url = Column(String(500), nullable=True)
    
    # NOVOS: Instagram específico
    instagram_id = Column(String(100), unique=True, nullable=True, index=True)  # ID interno do IG
    website = Column(String(500), nullable=True)
    business_category = Column(String(100), nullable=True)  # ex: "CREATORS"
    
    # Last sync timestamp
    last_synced = Column(DateTime, nullable=True)
    sync_status = Column(String(20), default="pending")  # pending, syncing, success, failed
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Post(Base):
    __tablename__ = "posts"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    influencer_id = Column(String, ForeignKey("influencers.id"), nullable=False)
    
    # Campos existentes
    caption = Column(Text, nullable=True)
    likes_count = Column(Integer, default=0)
    comments_count = Column(Integer, default=0)
    views_count = Column(Integer, nullable=True)
    timestamp = Column(DateTime, nullable=False)
    media_url = Column(String(500), nullable=True)
    
    # NOVOS: Instagram específico
    instagram_id = Column(String(100), unique=True, nullable=True, index=True)
    media_type = Column(String(20), nullable=True)  # IMAGE, VIDEO, CAROUSEL, REELS
    shares_count = Column(Integer, default=0)  # se disponível
    saves_count = Column(Integer, default=0)   # se disponível
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Comment(Base):
    __tablename__ = "comments"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    post_id = Column(String, ForeignKey("posts.id"), nullable=False)
    
    # Campos existentes
    text = Column(Text, nullable=True)
    author = Column(String(255), nullable=False)
    likes_count = Column(Integer, default=0)
    timestamp = Column(DateTime, nullable=False)
    
    # NOVOS: Instagram específico
    instagram_id = Column(String(100), unique=True, nullable=True, index=True)
    author_id = Column(String(100), nullable=True)  # ID do autor no IG
    
    created_at = Column(DateTime, default=datetime.utcnow)
```

---

## 🔌 5. ENDPOINT PARA SINCRONIZAR

### Adicionar a `backend/routes/analysis.py`:

```python
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database.database import get_db
from backend.services.instagram_data_sync import InstagramDataSync

router = APIRouter(prefix="/api/analysis", tags=["Analysis"])


@router.post("/sync-influencer/{username}")
async def sync_influencer_data(
    username: str,
    db: Session = Depends(get_db)
):
    """
    Sincronizar dados reais de um influencer do Instagram
    
    Args:
        username: @username (sem @)
        db: Database session
        
    Returns:
        Status da sincronização
    """
    try:
        sync_service = InstagramDataSync(db)
        result = sync_service.sync_complete_influencer(username)
        
        if result["success"]:
            return {
                "status": "success",
                "message": f"Synced {username} successfully",
                "data": result
            }
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to sync")
            )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@router.get("/influencer/{username}/real-data")
async def get_influencer_real_data(
    username: str,
    db: Session = Depends(get_db)
):
    """
    Obter dados reais sincronizados de um influencer
    """
    try:
        influencer = db.query(Influencer).filter(
            Influencer.username == username
        ).first()
        
        if not influencer:
            raise HTTPException(
                status_code=404,
                detail=f"Influencer {username} not found"
            )
        
        posts = db.query(Post).filter(
            Post.influencer_id == influencer.id
        ).all()
        
        return {
            "influencer": {
                "id": influencer.id,
                "username": influencer.username,
                "followers": influencer.followers,
                "bio": influencer.bio,
                "is_verified": influencer.is_verified,
                "last_synced": influencer.last_synced
            },
            "posts_count": len(posts),
            "posts": [
                {
                    "id": p.id,
                    "caption": p.caption[:100] + "..." if len(p.caption) > 100 else p.caption,
                    "likes": p.likes_count,
                    "comments": p.comments_count,
                    "timestamp": p.timestamp
                }
                for p in posts[:10]
            ]
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
```

---

## 🧪 6. TESTE COM DADOS REAIS

### Exemplo de teste:

```python
# tests/test_instagram_real.py

import pytest
from backend.services.instagram_data_sync import InstagramDataSync
from backend.database.models import Influencer, Post
from sqlalchemy.orm import Session


def test_sync_real_influencer(db: Session):
    """Sincronizar dados reais de um influencer"""
    
    sync = InstagramDataSync(db)
    result = sync.sync_complete_influencer("natgeo")
    
    assert result["success"] is True
    assert result["influencer"]["username"] == "natgeo"
    assert result["posts_synced"] > 0
    
    # Verificar no banco
    influencer = db.query(Influencer).filter(
        Influencer.username == "natgeo"
    ).first()
    
    assert influencer is not None
    assert influencer.followers > 1000000
    
    posts = db.query(Post).filter(
        Post.influencer_id == influencer.id
    ).all()
    
    assert len(posts) > 0


def test_analyze_real_influencer(db: Session):
    """Analisar dados reais"""
    
    from backend.services.analysis_service import AnalysisService
    
    # Sincronizar primeiro
    sync = InstagramDataSync(db)
    sync.sync_complete_influencer("techblogger")
    
    # Analisar
    analysis_service = AnalysisService(db)
    analysis = analysis_service.analyze_influencer("techblogger")
    
    assert analysis is not None
    assert analysis.total_posts_analyzed > 0
    assert analysis.average_sentiment_score >= -1
    assert analysis.average_sentiment_score <= 1
```

---

## 🛡️ 7. RATE LIMITING & BEST PRACTICES

### Instagram rate limits:

```
- 200 requisições por hora
- 10 requisições por segundo (para endpoints sensíveis)
- Backoff exponencial em 429 responses
```

### Implementar retry com backoff:

```python
import time
from functools import wraps

def retry_with_backoff(max_retries=3, base_delay=1):
    def decorator(func):
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_retries - 1:
                        raise
                    delay = base_delay * (2 ** attempt)
                    logger.warning(f"Retry {attempt+1}/{max_retries}, waiting {delay}s")
                    time.sleep(delay)
        return wrapper
    return decorator

@retry_with_backoff(max_retries=3)
def get_influencer_by_username(self, username):
    # Sua requisição aqui
    pass
```

---

## 📋 8. CHECKLIST IMPLEMENTAÇÃO

- [ ] Criar app no Facebook Developers
- [ ] Configurar `.env` com credenciais Instagram
- [ ] Instalar `requests` (já existe)
- [ ] Criar `backend/services/instagram_api.py`
- [ ] Criar `backend/services/instagram_data_sync.py`
- [ ] Adicionar campos aos models (instagram_id, etc)
- [ ] Criar migration do banco
- [ ] Implementar endpoint `/api/analysis/sync-influencer/{username}`
- [ ] Testar com influencer real (@natgeo, @techblogger, etc)
- [ ] Implementar análise dos dados reais
- [ ] Adicionar caching e retry logic
- [ ] Configurar monitoramento de sincronização
- [ ] Documentar fluxo para o usuário

---

## 🚀 9. FLUXO COMPLETO DE USO

```
1. Usuário faz login (Phase 1)
   POST /api/auth/login

2. Usuário pede para sincronizar influencer
   POST /api/analysis/sync-influencer/natgeo

3. Sistema faz:
   - Busca dados do Instagram API
   - Salva no banco de dados PostgreSQL
   - Executa análises (sentiment, etc)
   - Retorna resultados

4. Usuário vê dados reais em tempo real
   GET /api/analysis/influencer/natgeo/real-data

5. Monitorar continuamente (Fase 2 com N8N)
   - Schedule sincronizações diárias
   - Alertas sobre mudanças grandes
   - Tracking de trends
```

---

## 📊 10. PRÓXIMAS ETAPAS

### Curto prazo (essa semana):
1. ✅ Setup Facebook Developers
2. ✅ Implementar instagram_api.py
3. ✅ Implementar instagram_data_sync.py
4. ✅ Atualizar models
5. ✅ Criar endpoint de sync
6. ✅ Testar com influencers reais

### Médio prazo (próximas 2 semanas):
1. ❌ Implementar caching com Redis
2. ❌ Batch processing de múltiplos influencers
3. ❌ Queue system (Celery/RQ)
4. ❌ Webhook handling do Instagram

### Longo prazo (Fase 2+):
1. ❌ N8N workflows para sincronização automática
2. ❌ Supabase real-time sync
3. ❌ Flutterflow dashboard com dados reais

---

**Status**: Pronto para implementar
**Dependências**: Facebook App + Access Token
**Tempo estimado**: 4-6 horas
**Complexidade**: Média
