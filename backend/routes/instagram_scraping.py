"""
FastAPI Routes - Instagram Posts & Comments Scraping
Endpoints para scraping de posts e comentários
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import logging
from scripts.instagram.scraper_posts_comments import InstagramPostCommentsScraper
import json
from pathlib import Path

logger = logging.getLogger(__name__)

# Criar router
router = APIRouter(
    prefix="/api/instagram",
    tags=["Instagram Posts & Comments"]
)

# ============================================================================
# MODELOS PYDANTIC
# ============================================================================

class CommentSentiment(BaseModel):
    """Análise de sentimento de um comentário"""
    sentiment: str
    score: float
    positive_keywords: int
    negative_keywords: int


class Comment(BaseModel):
    """Modelo de comentário"""
    id: str
    text: str
    sentiment_analysis: CommentSentiment
    captured_at: str


class PostData(BaseModel):
    """Modelo de post"""
    shortcode: str
    post_url: str
    username: str
    comments_count: int
    comments: List[Comment]
    avg_sentiment_score: Optional[float] = None
    captured_at: str


class PostsCommentsResponse(BaseModel):
    """Resposta do scraping de posts e comentários"""
    status: str
    username: str
    analysis_date: str
    posts_analyzed: int
    total_comments: int
    posts: List[PostData]


class PostsCommentsRequest(BaseModel):
    """Request para scraping de posts e comentários"""
    username: str
    posts_limit: int = 5


# ============================================================================
# ENDPOINTS
# ============================================================================

@router.post(
    "/scrape-posts-comments",
    summary="Scrape posts and comments from account",
    description="Extrai posts e comentários de uma conta do Instagram"
)
def scrape_posts_comments(request: PostsCommentsRequest):
    """
    Scrape posts e comentários de uma conta
    
    Args:
        request: PostsCommentsRequest com username e posts_limit
        
    Returns:
        PostsCommentsResponse com posts e comentários
    """
    
    try:
        logger.info(f"Iniciando scraping de posts: @{request.username}")
        
        scraper = InstagramPostCommentsScraper(cache_dir="cache_instagram_posts")
        result = scraper.scrape_posts_and_comments(
            username=request.username,
            posts_limit=request.posts_limit
        )
        
        if result.get("status") != "success":
            raise HTTPException(
                status_code=400,
                detail=result.get("message", "Erro desconhecido")
            )
        
        return result
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro no endpoint: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Erro interno: {str(e)}"
        )


@router.get(
    "/scrape-posts-comments/{username}",
    summary="Scrape posts and comments (GET)",
    description="Versão GET do endpoint de scraping"
)
def scrape_posts_comments_get(
    username: str,
    posts_limit: int = 5
):
    """
    Scrape posts e comentários (método GET)
    
    Args:
        username: Username do Instagram
        posts_limit: Número máximo de posts (default: 5)
        
    Returns:
        Dados de posts e comentários
    """
    
    request = PostsCommentsRequest(
        username=username,
        posts_limit=posts_limit
    )
    
    return scrape_posts_comments(request)


@router.post(
    "/scrape-posts-comments-batch",
    summary="Scrape multiple accounts",
    description="Scraping de posts e comentários de múltiplas contas"
)
def scrape_posts_comments_batch(usernames: List[str], posts_limit: int = 3):
    """
    Scraping em lote para múltiplas contas
    
    Args:
        usernames: Lista de usernames
        posts_limit: Número máximo de posts por conta
        
    Returns:
        Lista com resultados de cada conta
    """
    
    import time
    
    results = []
    
    for i, username in enumerate(usernames):
        try:
            logger.info(f"Scraping {i+1}/{len(usernames)}: @{username}")
            
            request = PostsCommentsRequest(
                username=username,
                posts_limit=posts_limit
            )
            
            result = scrape_posts_comments(request)
            results.append(result)
            
            # Delay entre requisições
            if i < len(usernames) - 1:
                time.sleep(5)
        
        except Exception as e:
            logger.error(f"Erro ao processar @{username}: {e}")
            results.append({
                "status": "error",
                "username": username,
                "message": str(e)
            })
    
    return {
        "status": "batch_complete",
        "total_accounts": len(usernames),
        "successful": sum(1 for r in results if r.get("status") == "success"),
        "results": results
    }


@router.get(
    "/posts-comments-cache",
    summary="List posts & comments cache files",
    description="Listar arquivos de cache de posts e comentários"
)
def list_posts_comments_cache():
    """
    Listar arquivos de cache disponíveis
    
    Returns:
        Lista de arquivos no cache
    """
    
    try:
        cache_dir = Path("cache_instagram_posts")
        
        if not cache_dir.exists():
            return {
                "status": "success",
                "cache_dir": str(cache_dir),
                "files": [],
                "total": 0
            }
        
        files = sorted(cache_dir.glob("*.json"), key=lambda x: x.stat().st_mtime, reverse=True)
        
        file_list = []
        for file in files:
            file_list.append({
                "filename": file.name,
                "size_bytes": file.stat().st_size,
                "created": datetime.fromtimestamp(file.stat().st_mtime).isoformat()
            })
        
        return {
            "status": "success",
            "cache_dir": str(cache_dir),
            "files": file_list,
            "total": len(file_list)
        }
    
    except Exception as e:
        logger.error(f"Erro ao listar cache: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/posts-comments-cache/{filename}",
    summary="Get specific cache file",
    description="Obter conteúdo de um arquivo de cache específico"
)
def get_posts_comments_cache_file(filename: str):
    """
    Obter arquivo de cache específico
    
    Args:
        filename: Nome do arquivo
        
    Returns:
        Conteúdo do arquivo JSON
    """
    
    try:
        cache_file = Path("cache_instagram_posts") / filename
        
        if not cache_file.exists():
            raise HTTPException(status_code=404, detail="Arquivo não encontrado")
        
        if not cache_file.suffix == ".json":
            raise HTTPException(status_code=400, detail="Arquivo deve ser JSON")
        
        with open(cache_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return data
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao ler cache: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete(
    "/posts-comments-cache-clear",
    summary="Clear cache",
    description="Limpar todos os arquivos de cache"
)
def clear_posts_comments_cache(confirm: bool = False):
    """
    Limpar cache de posts e comentários
    
    Args:
        confirm: Confirmar limpeza
        
    Returns:
        Status da operação
    """
    
    if not confirm:
        return {
            "status": "warning",
            "message": "Forneça ?confirm=true para confirmar limpeza"
        }
    
    try:
        cache_dir = Path("cache_instagram_posts")
        
        if not cache_dir.exists():
            return {
                "status": "success",
                "message": "Cache já estava vazio",
                "files_deleted": 0
            }
        
        files = list(cache_dir.glob("*.json"))
        
        for file in files:
            file.unlink()
        
        logger.info(f"Cache limpo: {len(files)} arquivos deletados")
        
        return {
            "status": "success",
            "message": "Cache limpo com sucesso",
            "files_deleted": len(files)
        }
    
    except Exception as e:
        logger.error(f"Erro ao limpar cache: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# ENDPOINTS DE ESTATÍSTICAS
# ============================================================================

@router.get(
    "/posts-comments-stats",
    summary="Get statistics",
    description="Obter estatísticas dos dados coletados"
)
def get_posts_comments_stats():
    """
    Obter estatísticas de posts e comentários
    
    Returns:
        Estatísticas dos dados
    """
    
    try:
        cache_dir = Path("cache_instagram_posts")
        
        if not cache_dir.exists():
            return {
                "status": "success",
                "total_files": 0,
                "total_accounts": 0,
                "total_posts": 0,
                "total_comments": 0
            }
        
        files = list(cache_dir.glob("*.json"))
        
        total_posts = 0
        total_comments = 0
        accounts = set()
        
        for file in files:
            try:
                with open(file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                    if data.get("status") == "success":
                        total_posts += data.get("posts_analyzed", 0)
                        total_comments += data.get("total_comments", 0)
                        accounts.add(data.get("username", "unknown"))
            
            except Exception as e:
                logger.warning(f"Erro ao ler {file.name}: {e}")
        
        return {
            "status": "success",
            "total_files": len(files),
            "total_accounts": len(accounts),
            "total_posts": total_posts,
            "total_comments": total_comments,
            "cache_size_mb": sum(f.stat().st_size for f in files) / (1024 * 1024)
        }
    
    except Exception as e:
        logger.error(f"Erro ao calcular estatísticas: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Import datetime para o endpoint
from datetime import datetime
