#!/usr/bin/env python3
"""
Endpoint FastAPI para Web Scraping do Instagram
Integração do scraper profissional com o backend SENTRIX

Padrão: Baseado em rotas modulares como no projeto de scraping
"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import Optional, Dict, Any
import logging
import json
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/instagram", tags=["Instagram Web Scraping"])


# ============================================================================
# MODELS
# ============================================================================

class ScrapeRequest(BaseModel):
    """Request para web scraping"""
    username: str
    use_cache: bool = True


class ScrapeResponse(BaseModel):
    """Response do web scraping"""
    status: str
    username: Optional[str] = None
    profile: Optional[Dict[str, Any]] = None
    metrics: Optional[Dict[str, Any]] = None
    scraping_info: Optional[Dict[str, Any]] = None
    message: Optional[str] = None


# ============================================================================
# ENDPOINTS
# ============================================================================

@router.post("/scrape-profile")
async def scrape_instagram_profile(request: ScrapeRequest) -> ScrapeResponse:
    """
    Fazer web scraping de um perfil do Instagram
    
    Args:
        request: {
            "username": "instagram",
            "use_cache": true
        }
    
    Returns:
        Dados do perfil obtidos via web scraping
    
    Exemplo:
        POST /api/instagram/scrape-profile
        {
            "username": "elonmusk",
            "use_cache": true
        }
    """
    
    try:
        username = request.username.lstrip("@").strip()
        
        if not username:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username inválido"
            )
        
        logger.info(f"Web scraping iniciado: @{username}")
        
        # Importar scraper
        from scraper_instagram_profissional import InstagramWebScraper
        
        # Criar scraper
        scraper = InstagramWebScraper(cache_dir="cache_instagram")
        
        # Executar scraping
        result = scraper.scrape_profile(username)
        
        if result.get("status") != "success":
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result.get("message", "Erro no web scraping")
            )
        
        return ScrapeResponse(
            status="success",
            username=result.get("username"),
            profile=result.get("profile"),
            metrics=result.get("metrics"),
            scraping_info=result.get("scraping_info")
        )
    
    except Exception as e:
        logger.error(f"Erro ao fazer web scraping: {e}")
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro no web scraping: {str(e)}"
        )


@router.get("/scrape-profile/{username}")
async def scrape_instagram_profile_get(username: str) -> ScrapeResponse:
    """
    Fazer web scraping de um perfil (GET version)
    
    Args:
        username: Username do Instagram (sem @)
    
    Returns:
        Dados do perfil
    
    Exemplo:
        GET /api/instagram/scrape-profile/elonmusk
    """
    
    request = ScrapeRequest(username=username, use_cache=True)
    return await scrape_instagram_profile(request)


@router.post("/scrape-multiple")
async def scrape_multiple_profiles(usernames: list[str]) -> Dict[str, Any]:
    """
    Fazer web scraping de múltiplos perfis
    
    Args:
        usernames: Lista de usernames
    
    Returns:
        Resultados de cada perfil
    
    Exemplo:
        POST /api/instagram/scrape-multiple
        ["instagram", "elonmusk", "nasa"]
    """
    
    try:
        from scraper_instagram_profissional import InstagramWebScraper
        import time
        
        scraper = InstagramWebScraper(cache_dir="cache_instagram")
        results = {}
        
        for i, username in enumerate(usernames):
            try:
                # Pequeno delay para evitar rate limit
                if i > 0:
                    time.sleep(3)
                
                username = username.lstrip("@").strip()
                result = scraper.scrape_profile(username)
                
                results[username] = {
                    "status": result.get("status"),
                    "metrics": result.get("metrics") if result.get("status") == "success" else None,
                    "error": result.get("message") if result.get("status") == "error" else None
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
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/cache-list")
async def list_cache_files() -> Dict[str, Any]:
    """
    Listar arquivos em cache
    
    Returns:
        Lista de arquivos em cache
    
    Exemplo:
        GET /api/instagram/cache-list
    """
    
    try:
        cache_dir = Path("cache_instagram")
        
        if not cache_dir.exists():
            return {
                "status": "success",
                "cache_dir": str(cache_dir),
                "files_count": 0,
                "files": []
            }
        
        files = list(cache_dir.glob("*.json"))
        
        return {
            "status": "success",
            "cache_dir": str(cache_dir),
            "files_count": len(files),
            "files": [
                {
                    "filename": f.name,
                    "size": f.stat().st_size,
                    "created": datetime.fromtimestamp(f.stat().st_ctime).isoformat()
                }
                for f in sorted(files, key=lambda x: x.stat().st_ctime, reverse=True)
            ]
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.delete("/cache-clear")
async def clear_cache() -> Dict[str, Any]:
    """
    Limpar cache de web scraping
    
    Returns:
        Status de limpeza
    
    Exemplo:
        DELETE /api/instagram/cache-clear
    """
    
    try:
        import shutil
        
        cache_dir = Path("cache_instagram")
        
        if cache_dir.exists():
            files_removed = len(list(cache_dir.glob("*.json")))
            shutil.rmtree(cache_dir)
            cache_dir.mkdir()
            
            return {
                "status": "success",
                "message": f"Cache limpo ({files_removed} arquivos removidos)"
            }
        
        return {
            "status": "success",
            "message": "Cache já estava vazio"
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
