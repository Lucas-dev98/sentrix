"""
API Endpoint para Verificar Qualquer Conta do Instagram
Sem necessidade de autorização do alvo
"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import Optional, Dict, Any
import logging
import json
from datetime import datetime

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/instagram", tags=["Instagram Public"])


# ============================================================================
# MODELS
# ============================================================================

class PublicAccountRequest(BaseModel):
    """Request para análise de conta pública"""
    username: str


class PublicAccountResponse(BaseModel):
    """Response com dados da conta pública"""
    username: str
    status: str
    profile: Optional[Dict[str, Any]] = None
    metrics: Optional[Dict[str, Any]] = None
    message: Optional[str] = None


# ============================================================================
# ENDPOINTS
# ============================================================================

@router.post("/public-account")
async def analyze_public_account(request: PublicAccountRequest) -> PublicAccountResponse:
    """
    Analisar qualquer conta pública do Instagram
    
    Não requer autorização do alvo - funciona com qualquer conta pública
    
    Args:
        request: {
            "username": "uvvoficial"  (sem @ necessário)
        }
    
    Returns:
        Dados da conta pública (seguidores, posts, verificação, etc)
    
    Exemplo:
        POST /api/instagram/public-account
        {
            "username": "uvvoficial"
        }
    """
    
    try:
        username = request.username.lstrip("@").strip()
        
        if not username:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username inválido"
            )
        
        logger.info(f"Analisando conta pública: {username}")
        
        # Tentar usar instagrapi primeiro (melhor cobertura)
        try:
            from instagrapi import Client
            client = Client()
            user_info = client.user_info_by_username(username)
            
            response_data = {
                "username": user_info.username,
                "status": "success",
                "profile": {
                    "name": user_info.full_name,
                    "bio": user_info.biography,
                    "verified": user_info.is_verified,
                    "private": user_info.is_private,
                    "website": user_info.external_url,
                    "profile_picture": user_info.profile_pic_url
                },
                "metrics": {
                    "followers": user_info.follower_count,
                    "following": user_info.following_count,
                    "posts": user_info.media_count,
                    "engagement_type": _classify_account(user_info.follower_count)
                },
                "message": "Dados obtidos com sucesso"
            }
            
            return PublicAccountResponse(**response_data)
            
        except ImportError:
            # Fallback para Graph API se instagrapi não estiver instalado
            logger.warning("instagrapi não instalado, usando Graph API")
            
            response_data = {
                "username": username,
                "status": "limited",
                "profile": None,
                "metrics": None,
                "message": "instagrapi não instalado. Execute: pip install instagrapi"
            }
            
            return PublicAccountResponse(**response_data)
        
    except Exception as e:
        logger.error(f"Erro ao analisar conta pública {request.username}: {e}")
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao analisar conta: {str(e)}"
        )


@router.get("/public-account/{username}")
async def get_public_account(username: str) -> PublicAccountResponse:
    """
    Obter informações de uma conta pública (GET version)
    
    Args:
        username: Username do Instagram (sem @)
    
    Returns:
        Dados públicos da conta
    
    Exemplo:
        GET /api/instagram/public-account/uvvoficial
    """
    
    request = PublicAccountRequest(username=username)
    return await analyze_public_account(request)


@router.post("/search-multiple")
async def search_multiple_accounts(usernames: list[str]) -> Dict[str, Any]:
    """
    Buscar múltiplas contas de uma vez
    
    Args:
        usernames: Lista de usernames
    
    Returns:
        Dicionário com análise de cada conta
    
    Exemplo:
        POST /api/instagram/search-multiple
        ["uvvoficial", "instagram", "elonmusk"]
    """
    
    results = {}
    
    try:
        from instagrapi import Client
        client = Client()
        
        for username in usernames:
            try:
                username = username.lstrip("@").strip()
                user_info = client.user_info_by_username(username)
                
                results[username] = {
                    "status": "success",
                    "followers": user_info.follower_count,
                    "posts": user_info.media_count,
                    "verified": user_info.is_verified,
                    "engagement_type": _classify_account(user_info.follower_count)
                }
            except Exception as e:
                results[username] = {
                    "status": "error",
                    "error": str(e)
                }
        
        return {
            "status": "completed",
            "timestamp": datetime.now().isoformat(),
            "total": len(usernames),
            "results": results
        }
    
    except ImportError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="instagrapi não instalado. Execute: pip install instagrapi"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def _classify_account(followers: int) -> str:
    """Classificar tipo de influenciador"""
    if followers >= 1000000:
        return "🔥 Mega Influencer (1M+)"
    elif followers >= 100000:
        return "⭐ Macro Influencer (100K+)"
    elif followers >= 10000:
        return "📈 Mid-tier Influencer (10K+)"
    elif followers >= 1000:
        return "🎯 Micro Influencer (1K+)"
    else:
        return "👥 Nano Influencer (<1K)"
