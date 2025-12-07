"""
Instagram Real Data Sync Service
Sincroniza dados reais do Instagram com o banco de dados local
"""

import logging
from typing import Optional, Dict, List, Any
from datetime import datetime
from sqlalchemy.orm import Session

from src.instagram_graph_api import InstagramGraphAPIClient
from backend.database.models import (
    Influencer, Post, Comment, InfluencerAnalysis, Trend
)
from backend.services.analysis_service import AnalysisService
from backend.security import SecuritySettings

logger = logging.getLogger(__name__)


class InstagramRealDataSyncService:
    """Sincronizar dados reais do Instagram com banco de dados"""
    
    def __init__(self, db: Session, client: InstagramGraphAPIClient):
        """
        Inicializar serviço
        
        Args:
            db: Sessão do banco de dados
            client: Cliente Instagram Graph API
        """
        self.db = db
        self.client = client
        self.analysis_service = AnalysisService(db)
    
    def sync_influencer(self, instagram_user_id: str) -> Optional[Influencer]:
        """
        Sincronizar dados completos de um influenciador
        
        Args:
            instagram_user_id: ID do usuário Instagram
            
        Returns:
            Influencer sincronizado ou None se falhar
        """
        try:
            logger.info(f"Syncing influencer: {instagram_user_id}")
            
            # 1. Obter dados da conta
            account_data = self.client.get_business_account(instagram_user_id)
            
            if "error" in account_data:
                logger.error(f"Account fetch failed: {account_data['error']}")
                return None
            
            # 2. Buscar ou criar influenciador
            username = account_data.get("username", f"user_{instagram_user_id}")
            influencer = self.db.query(Influencer).filter(
                Influencer.username == username
            ).first()
            
            if not influencer:
                influencer = Influencer(username=username)
                logger.info(f"Created new influencer: {username}")
            
            # 3. Atualizar dados da conta
            influencer.followers = account_data.get("followers_count", 0)
            influencer.following = account_data.get("follows_count", 0)
            influencer.bio = account_data.get("biography", "")
            influencer.profile_pic_url = account_data.get("profile_picture_url")
            influencer.ig_id = instagram_user_id
            
            self.db.add(influencer)
            self.db.commit()
            logger.info(f"Updated influencer: {username}")
            
            # 4. Sincronizar posts
            self._sync_posts(influencer, instagram_user_id)
            
            # 5. Executar análise
            self.analysis_service.analyze_influencer(username)
            
            return influencer
            
        except Exception as e:
            logger.error(f"Sync influencer failed: {e}")
            self.db.rollback()
            return None
    
    def _sync_posts(
        self,
        influencer: Influencer,
        instagram_user_id: str,
        limit: int = 50
    ):
        """
        Sincronizar posts/media do influenciador
        
        Args:
            influencer: Objeto Influencer
            instagram_user_id: ID do usuário Instagram
            limit: Limite de posts a sincronizar
        """
        try:
            logger.info(f"Syncing posts for: {influencer.username}")
            
            media_response = self.client.get_media(instagram_user_id, limit=limit)
            media_list = media_response.get("data", [])
            
            for i, media_data in enumerate(media_list):
                # Verificar se post já existe
                post = self.db.query(Post).filter(
                    Post.instagram_id == media_data["id"]
                ).first()
                
                if not post:
                    post = Post(
                        influencer_id=influencer.id,
                        instagram_id=media_data["id"]
                    )
                
                # Atualizar dados do post
                post.caption = media_data.get("caption", "")
                post.likes = media_data.get("like_count", 0)
                post.comments_count = media_data.get("comments_count", 0)
                post.media_type = media_data.get("media_type", "IMAGE")
                post.media_url = media_data.get("media_url")
                post.permalink = media_data.get("permalink")
                
                # Parse timestamp
                try:
                    post.posted_at = datetime.fromisoformat(
                        media_data["timestamp"].replace('Z', '+00:00')
                    )
                except:
                    pass
                
                self.db.add(post)
                
                # Sincronizar comentários
                if i < 10:  # Apenas primeiros 10 posts
                    self._sync_comments(post, media_data["id"])
            
            self.db.commit()
            logger.info(f"Synced {len(media_list)} posts")
            
        except Exception as e:
            logger.error(f"Sync posts failed: {e}")
            self.db.rollback()
    
    def _sync_comments(self, post: Post, media_id: str, limit: int = 50):
        """
        Sincronizar comentários de um post
        
        Args:
            post: Objeto Post
            media_id: ID do media/post
            limit: Limite de comentários
        """
        try:
            comments_response = self.client.get_comments(media_id, limit=limit)
            comments_list = comments_response.get("data", [])
            
            for comment_data in comments_list:
                # Verificar se comentário já existe
                comment = self.db.query(Comment).filter(
                    Comment.instagram_id == comment_data["id"]
                ).first()
                
                if not comment:
                    comment = Comment(
                        post_id=post.id,
                        instagram_id=comment_data["id"]
                    )
                
                # Atualizar dados do comentário
                comment.author = comment_data.get("username", "unknown")
                comment.text = comment_data.get("text", "")
                comment.likes = comment_data.get("like_count", 0)
                
                try:
                    comment.created_at = datetime.fromisoformat(
                        comment_data["timestamp"].replace('Z', '+00:00')
                    )
                except:
                    pass
                
                self.db.add(comment)
            
            self.db.commit()
            logger.info(f"Synced {len(comments_list)} comments for post")
            
        except Exception as e:
            logger.error(f"Sync comments failed: {e}")
            self.db.rollback()
    
    def sync_hashtag_trend(
        self,
        hashtag_name: str,
        instagram_user_id: str,
        limit: int = 30
    ) -> Optional[Trend]:
        """
        Sincronizar trend de hashtag
        
        Args:
            hashtag_name: Nome da hashtag (sem #)
            instagram_user_id: ID do usuário para busca
            limit: Limite de posts
            
        Returns:
            Trend objeto ou None se falhar
        """
        try:
            logger.info(f"Syncing hashtag trend: #{hashtag_name}")
            
            # Buscar hashtag ID
            hashtag_response = self.client.search_hashtag(
                hashtag_name,
                instagram_user_id
            )
            hashtag_data = hashtag_response.get("data", [])
            
            if not hashtag_data:
                logger.warning(f"Hashtag not found: {hashtag_name}")
                return None
            
            hashtag_id = hashtag_data[0]["id"]
            
            # Obter posts recentes com hashtag
            media_response = self.client.get_hashtag_recent_media(
                hashtag_id,
                limit=limit
            )
            media_list = media_response.get("data", [])
            
            # Calcular métricas
            total_posts = len(media_list)
            avg_likes = sum(m.get("like_count", 0) for m in media_list) / total_posts if total_posts > 0 else 0
            avg_comments = sum(m.get("comments_count", 0) for m in media_list) / total_posts if total_posts > 0 else 0
            
            # Buscar ou criar trend
            trend = self.db.query(Trend).filter(
                Trend.hashtag == hashtag_name
            ).first()
            
            if not trend:
                trend = Trend(hashtag=hashtag_name)
            
            trend.posts_count = total_posts
            trend.avg_engagement = (avg_likes + avg_comments) / 2
            trend.last_updated = datetime.utcnow()
            
            self.db.add(trend)
            self.db.commit()
            
            logger.info(f"Synced hashtag trend: #{hashtag_name} ({total_posts} posts)")
            return trend
            
        except Exception as e:
            logger.error(f"Sync hashtag trend failed: {e}")
            self.db.rollback()
            return None
    
    def get_sync_status(self) -> Dict[str, Any]:
        """Obter status da sincronização"""
        return {
            "status": "ready",
            "influencers_count": self.db.query(Influencer).count(),
            "posts_count": self.db.query(Post).count(),
            "comments_count": self.db.query(Comment).count(),
            "last_sync": datetime.utcnow().isoformat(),
            "api_connected": self.client.validate_token()
        }


# ============================================================================
# FACTORY FUNCTION
# ============================================================================

def create_real_data_sync_service(
    db: Session,
    app_id: str,
    app_secret: str,
    access_token: str
) -> InstagramRealDataSyncService:
    """
    Factory para criar serviço de sincronização
    
    Args:
        db: Sessão do banco
        app_id: App ID (4335303270088707)
        app_secret: App Secret
        access_token: Access Token
        
    Returns:
        InstagramRealDataSyncService configurado
    """
    from src.instagram_graph_api import create_instagram_client
    
    client = create_instagram_client(app_id, app_secret, access_token)
    return InstagramRealDataSyncService(db, client)
