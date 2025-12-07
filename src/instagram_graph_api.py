"""
Instagram Graph API Client
Integração com dados reais do Instagram
"""

import requests
import logging
from typing import Optional, Dict, List, Any
from datetime import datetime, timedelta
import json

logger = logging.getLogger(__name__)


class InstagramGraphAPIClient:
    """Client para Instagram Graph API (versão 18.0+)"""
    
    BASE_URL = "https://graph.instagram.com"
    API_VERSION = "v18.0"
    
    def __init__(self, access_token: str, app_id: str, app_secret: str):
        """
        Inicializar cliente
        
        Args:
            access_token: Long-lived access token do Instagram
            app_id: App ID do Sentrix
            app_secret: App Secret do Sentrix
        """
        self.access_token = access_token
        self.app_id = app_id
        self.app_secret = app_secret
        self.session = requests.Session()
        self.session.headers.update({"Authorization": f"Bearer {access_token}"})
    
    def _make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict] = None,
        data: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """Fazer request à Graph API"""
        url = f"{self.BASE_URL}/{self.API_VERSION}/{endpoint}"
        
        try:
            if method == "GET":
                response = self.session.get(url, params=params)
            elif method == "POST":
                response = self.session.post(url, data=data, params=params)
            else:
                raise ValueError(f"Método HTTP não suportado: {method}")
            
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Instagram API Error: {str(e)}")
            raise
    
    # ========================================================================
    # MÉTODOS PÚBLICOS
    # ========================================================================
    
    def get_business_account(self, instagram_user_id: str) -> Dict[str, Any]:
        """
        Obter informações da conta de negócio
        
        Args:
            instagram_user_id: ID do usuário Instagram (business account)
            
        Returns:
            Dados da conta
        """
        fields = [
            "id",
            "username",
            "name",
            "biography",
            "profile_picture_url",
            "followers_count",
            "follows_count",
            "ig_id",
            "website",
            "ig_username",
            "media_count"
        ]
        
        return self._make_request(
            "GET",
            instagram_user_id,
            params={"fields": ",".join(fields)}
        )
    
    def get_user_by_username(self, username: str) -> Dict[str, Any]:
        """
        Buscar usuário pelo username
        
        Args:
            username: Username do Instagram (@handle)
            
        Returns:
            ID e dados do usuário
        """
        # Buscar pelo username (requires permission: instagram_basic)
        result = self._make_request(
            "GET",
            f"ig_hashtag_search",
            params={
                "user_id": self.app_id,
                "fields": "id,username"
            }
        )
        return result
    
    def get_media(
        self,
        instagram_user_id: str,
        limit: int = 25,
        after: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Obter posts/media do usuário
        
        Args:
            instagram_user_id: ID do usuário Instagram
            limit: Limite de posts (máx 100)
            after: Token para próxima página
            
        Returns:
            Lista de posts com dados
        """
        fields = [
            "id",
            "caption",
            "media_type",
            "media_url",
            "permalink",
            "timestamp",
            "like_count",
            "comments_count",
            "username"
        ]
        
        params = {
            "fields": ",".join(fields),
            "limit": min(limit, 100)
        }
        
        if after:
            params["after"] = after
        
        return self._make_request(
            "GET",
            f"{instagram_user_id}/media",
            params=params
        )
    
    def get_media_insights(self, media_id: str) -> Dict[str, Any]:
        """
        Obter insights detalhados de um post
        
        Args:
            media_id: ID do post
            
        Returns:
            Insights: likes, comments, shares, impressions, reach
        """
        metrics = [
            "engagement",
            "impressions",
            "reach",
            "saved",
            "video_views",
            "ig_reels_avg_watch_time",
            "ig_reels_total_plays"
        ]
        
        return self._make_request(
            "GET",
            f"{media_id}/insights",
            params={"metric": ",".join(metrics)}
        )
    
    def get_comments(self, media_id: str, limit: int = 100) -> Dict[str, Any]:
        """
        Obter comentários de um post
        
        Args:
            media_id: ID do post
            limit: Limite de comentários
            
        Returns:
            Lista de comentários com dados
        """
        fields = [
            "id",
            "text",
            "timestamp",
            "username",
            "like_count",
            "user"
        ]
        
        return self._make_request(
            "GET",
            f"{media_id}/comments",
            params={
                "fields": ",".join(fields),
                "limit": min(limit, 100)
            }
        )
    
    def get_user_insights(self, instagram_user_id: str) -> Dict[str, Any]:
        """
        Obter insights gerais do usuário
        
        Args:
            instagram_user_id: ID do usuário Instagram
            
        Returns:
            Insights: followers, growth, demographics
        """
        metrics = [
            "follower_count",
            "get_metrics",
            "impressions",
            "reach"
        ]
        
        try:
            return self._make_request(
                "GET",
                f"{instagram_user_id}/insights",
                params={"metric": ",".join(metrics)}
            )
        except Exception as e:
            logger.warning(f"Could not fetch user insights: {e}")
            return {}
    
    def get_stories(self, instagram_user_id: str, limit: int = 25) -> Dict[str, Any]:
        """
        Obter stories recentes (se business account)
        
        Args:
            instagram_user_id: ID do usuário Instagram
            limit: Limite de stories
            
        Returns:
            Lista de stories
        """
        fields = [
            "id",
            "ig_id",
            "media_type",
            "media_url",
            "permalink",
            "timestamp",
            "username"
        ]
        
        return self._make_request(
            "GET",
            f"{instagram_user_id}/stories",
            params={
                "fields": ",".join(fields),
                "limit": min(limit, 100)
            }
        )
    
    def search_hashtag(self, hashtag_name: str, ig_user_id: str) -> Dict[str, Any]:
        """
        Buscar hashtag
        
        Args:
            hashtag_name: Nome da hashtag (sem #)
            ig_user_id: ID do usuário Instagram (necessário para busca)
            
        Returns:
            ID e dados da hashtag
        """
        return self._make_request(
            "GET",
            "ig_hashtag_search",
            params={
                "user_id": ig_user_id,
                "fields": "id,name",
                "search_string": hashtag_name
            }
        )
    
    def get_hashtag_recent_media(self, hashtag_id: str, limit: int = 50) -> Dict[str, Any]:
        """
        Obter media recente com hashtag
        
        Args:
            hashtag_id: ID da hashtag
            limit: Limite de posts
            
        Returns:
            Lista de posts com hashtag
        """
        fields = [
            "id",
            "caption",
            "media_type",
            "media_url",
            "permalink",
            "timestamp",
            "like_count",
            "comments_count",
            "username"
        ]
        
        return self._make_request(
            "GET",
            f"{hashtag_id}/recent_media",
            params={
                "fields": ",".join(fields),
                "limit": min(limit, 100)
            }
        )
    
    def get_followers_data(
        self,
        instagram_user_id: str,
        limit: int = 100,
        after: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Obter dados de seguidores (requer permissão especial)
        
        Args:
            instagram_user_id: ID do usuário Instagram
            limit: Limite de followers
            after: Token para próxima página
            
        Returns:
            Lista de seguidores
        """
        fields = [
            "id",
            "username",
            "name",
            "biography",
            "profile_picture_url",
            "followers_count"
        ]
        
        params = {
            "fields": ",".join(fields),
            "limit": min(limit, 100)
        }
        
        if after:
            params["after"] = after
        
        try:
            return self._make_request(
                "GET",
                f"{instagram_user_id}/followers",
                params=params
            )
        except Exception as e:
            logger.warning(f"Could not fetch followers (may need special permission): {e}")
            return {"data": []}
    
    def validate_token(self) -> bool:
        """
        Validar se o token de acesso é válido
        
        Returns:
            True se válido, False caso contrário
        """
        try:
            result = self._make_request(
                "GET",
                "me",
                params={"fields": "id,username"}
            )
            return "id" in result
        except Exception as e:
            logger.error(f"Token validation failed: {e}")
            return False
    
    def refresh_long_lived_token(self) -> Optional[str]:
        """
        Obter novo long-lived access token
        
        Returns:
            Novo access token ou None se falhar
        """
        try:
            result = self._make_request(
                "GET",
                "refresh_access_token",
                params={
                    "grant_type": "ig_refresh_token",
                    "access_token": self.access_token
                }
            )
            
            if "access_token" in result:
                self.access_token = result["access_token"]
                logger.info("Access token refreshed successfully")
                return result["access_token"]
            
            return None
            
        except Exception as e:
            logger.error(f"Token refresh failed: {e}")
            return None


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def create_instagram_client(
    app_id: str,
    app_secret: str,
    access_token: str
) -> InstagramGraphAPIClient:
    """
    Factory para criar cliente Instagram
    
    Args:
        app_id: ID da aplicação (4335303270088707)
        app_secret: Secret da aplicação
        access_token: Long-lived access token
        
    Returns:
        InstagramGraphAPIClient configurado
    """
    return InstagramGraphAPIClient(
        access_token=access_token,
        app_id=app_id,
        app_secret=app_secret
    )
