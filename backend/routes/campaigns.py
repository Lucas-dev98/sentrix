"""
Routes: Campaigns
Endpoints para gerenciar campanhas e monitoramento de creators
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from backend.database.database import get_db_session
from backend.database.models import (
    Company, Influencer, InfluencerAnalysis, Post, Comment
)
from backend.services.analysis_service import AnalysisService
from backend.services.matching_service import MatchingService
from src.instagram_scraper import get_scraper
from pydantic import BaseModel
from typing import List, Optional, Dict
from uuid import uuid4
from datetime import datetime
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/campaigns", tags=["campaigns"])

# ============================================================
# SCHEMAS
# ============================================================

class CreatorMonitoring(BaseModel):
    """Dados para monitorar um creator contratado"""
    creator_username: str
    company_id: str


class CreatorMonitoringResponse(BaseModel):
    """Resposta do monitoramento"""
    creator_username: str
    posts_analyzed: int
    comments_analyzed: int
    sentiment_summary: Dict
    main_topics: List[str]
    key_keywords: List[str]
    trend: str
    status: str


class DiscoveryRequest(BaseModel):
    """Requisição para descobrir novos creators"""
    company_id: str
    min_followers: int = 1000
    max_followers: int = 500000
    min_sentiment_score: float = 0.6
    max_results: int = 10


class DiscoveryResult(BaseModel):
    """Resultado da descoberta"""
    creator_username: str
    followers: int
    match_score: float
    sentiment_score: float
    semantic_score: float
    main_topics: List[str]
    recommendation_reason: str


# ============================================================
# CENÁRIO 01: MONITORAR CREATORS CONTRATADOS
# ============================================================

@router.post("/monitor-creator", response_model=CreatorMonitoringResponse)
async def monitor_creator(
    request: CreatorMonitoring,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db_session)
):
    """
    Cenário 01: Monitorar um creator já contratado pela empresa
    
    Fluxo:
    1. Scrape posts e comentários do Instagram
    2. Análise de sentimento dos comentários
    3. Análise semântica para extrair tópicos e entidades
    4. Gerar relatório de engajamento e percepção
    
    - **creator_username**: Username do creator no Instagram
    - **company_id**: ID da empresa contratante
    """
    
    # Validar empresa
    company = db.query(Company).filter(Company.id == request.company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Empresa não encontrada")
    
    logger.info(f"📊 Iniciando monitoramento de @{request.creator_username} para {company.name}")
    
    try:
        # ========== PASSO 1: SCRAPE ==========
        logger.info(f"🔄 Scrapeando dados de @{request.creator_username}...")
        scraper = get_scraper()
        scraped_data = scraper.scrape_influencer(request.creator_username)
        
        # Verificar ou criar influencer
        influencer = db.query(Influencer).filter(
            Influencer.username == request.creator_username
        ).first()
        
        if not influencer:
            influencer = Influencer(
                id=str(uuid4()),
                username=request.creator_username,
                followers=scraped_data['profile']['follower_count'],
                bio=scraped_data['profile'].get('bio', ''),
                is_verified=scraped_data['profile'].get('verified', False)
            )
            db.add(influencer)
            db.flush()
            logger.info(f"✅ Influencer criado: @{request.creator_username}")
        else:
            # Atualizar dados
            influencer.followers = scraped_data['profile']['follower_count']
            influencer.bio = scraped_data['profile'].get('bio', '')
            db.commit()
            logger.info(f"✅ Influencer atualizado: @{request.creator_username}")
        
        # Salvar posts e comentários
        posts_count = 0
        comments_count = 0
        all_comments_text = []
        
        for post_data in scraped_data['posts']:
            post = Post(
                id=str(uuid4()),
                influencer_id=influencer.id,
                post_id=post_data['id'],
                caption=post_data.get('caption', ''),
                likes=post_data.get('likes', 0),
                comments_count=post_data.get('comments_count', 0),
            )
            db.add(post)
            db.flush()
            posts_count += 1
            
            # Salvar comentários
            for comment_data in post_data.get('comments', []):
                comment = Comment(
                    comment_id=comment_data['id'],
                    post_id=post.id,
                    text=comment_data['text'],
                    author=comment_data.get('author', 'unknown'),
                    likes=comment_data.get('likes', 0),
                )
                db.add(comment)
                comments_count += 1
                all_comments_text.append(comment_data['text'])
        
        db.commit()
        logger.info(f"✅ Salvos {posts_count} posts e {comments_count} comentários")
        
        # ========== PASSO 2: ANÁLISE DE SENTIMENTO + SEMÂNTICA ==========
        logger.info("🧠 Executando análise de sentimento + semântica...")
        
        # Criar análise
        analysis_service = AnalysisService(db)
        analysis_result = analysis_service.analyze_influencer(
            influencer.username
        )
        
        logger.info(f"✅ Análise concluída")
        
        # ========== PASSO 3: GERAR INSIGHTS ==========
        analysis = (
            db.query(InfluencerAnalysis)
            .filter(InfluencerAnalysis.influencer_id == influencer.id)
            .order_by(InfluencerAnalysis.created_at.desc())
            .first()
        )
        
        if not analysis:
            raise HTTPException(
                status_code=500,
                detail="Erro ao processar análise"
            )
        
        # Calcular percentagens de sentimento
        total_sentiments = analysis.positive_count + analysis.negative_count + analysis.neutral_count
        if total_sentiments > 0:
            positive_pct = (analysis.positive_count / total_sentiments) * 100
            negative_pct = (analysis.negative_count / total_sentiments) * 100
            neutral_pct = (analysis.neutral_count / total_sentiments) * 100
        else:
            positive_pct = negative_pct = neutral_pct = 0
        
        # Resposta estruturada
        return CreatorMonitoringResponse(
            creator_username=request.creator_username,
            posts_analyzed=posts_count,
            comments_analyzed=comments_count,
            sentiment_summary={
                "positive": positive_pct,
                "negative": negative_pct,
                "neutral": neutral_pct,
                "overall_score": analysis.average_sentiment_score or 0
            },
            main_topics=analysis.top_topics or [],
            key_keywords=[
                kw for kw in (analysis.top_keywords or [])[:5]
            ],
            trend=analysis.sentiment_trend or "stable",
            status="✅ Monitoramento completo"
        )
    
    except Exception as e:
        logger.error(f"❌ Erro no monitoramento: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Erro: {str(e)}")


@router.get("/monitor-creator/{creator_username}/history")
async def get_creator_history(
    creator_username: str,
    company_id: str,
    db: Session = Depends(get_db_session)
):
    """
    Obter histórico de monitoramento de um creator
    
    Mostra evolução de:
    - Sentimento ao longo do tempo
    - Tópicos principais
    - Taxa de engajamento
    """
    
    influencer = db.query(Influencer).filter(
        Influencer.username == creator_username
    ).first()
    
    if not influencer:
        raise HTTPException(status_code=404, detail="Creator não encontrado")
    
    # Buscar últimas 5 análises
    analyses = (
        db.query(InfluencerAnalysis)
        .filter(InfluencerAnalysis.influencer_id == influencer.id)
        .order_by(InfluencerAnalysis.created_at.desc())
        .limit(5)
        .all()
    )
    
    if not analyses:
        raise HTTPException(status_code=404, detail="Nenhuma análise encontrada")
    
    history = []
    for a in analyses:
        total_sentiments = a.positive_count + a.negative_count + a.neutral_count
        if total_sentiments > 0:
            positive_pct = (a.positive_count / total_sentiments) * 100
            negative_pct = (a.negative_count / total_sentiments) * 100
            neutral_pct = (a.neutral_count / total_sentiments) * 100
        else:
            positive_pct = negative_pct = neutral_pct = 0
        
        history.append({
            "date": a.created_at.isoformat(),
            "sentiment_positive": positive_pct,
            "sentiment_negative": negative_pct,
            "sentiment_neutral": neutral_pct,
            "posts_analyzed": a.total_posts_analyzed,
            "comments_analyzed": a.total_comments_analyzed,
            "main_topics": a.top_topics,
            "trend": a.sentiment_trend
        })
    
    return {
        "creator": creator_username,
        "total_analyses": len(analyses),
        "history": history
    }


@router.get("/monitor-creator/{creator_username}/issues")
async def get_creator_issues(
    creator_username: str,
    company_id: str,
    db: Session = Depends(get_db_session)
):
    """
    Detectar possíveis problemas/alertas no creator
    
    Identifica:
    - ⚠️ Aumento de sentimento negativo
    - ⚠️ Controvérsias detectadas
    - ⚠️ Queda de engajamento
    - ⚠️ Desalinhamento com marca
    """
    
    influencer = db.query(Influencer).filter(
        Influencer.username == creator_username
    ).first()
    
    if not influencer:
        raise HTTPException(status_code=404, detail="Creator não encontrado")
    
    # Buscar análise mais recente
    latest_analysis = (
        db.query(InfluencerAnalysis)
        .filter(InfluencerAnalysis.influencer_id == influencer.id)
        .order_by(InfluencerAnalysis.created_at.desc())
        .first()
    )
    
    if not latest_analysis:
        return {
            "creator": creator_username,
            "issues": [],
            "message": "Sem dados de análise"
        }
    
    issues = []
    
    # Calcular percentagem de sentimento negativo
    total_sentiments = latest_analysis.positive_count + latest_analysis.negative_count + latest_analysis.neutral_count
    if total_sentiments > 0:
        negative_pct = (latest_analysis.negative_count / total_sentiments) * 100
    else:
        negative_pct = 0
    
    # Detectar problemas
    if negative_pct > 30:
        issues.append({
            "type": "⚠️ Sentimento Negativo Elevado",
            "severity": "HIGH",
            "description": f"Detectado {negative_pct:.0f}% de sentimento negativo nos comentários",
            "recommendation": "Revisar posts recentes e responder comentários negativos"
        })
    
    if (latest_analysis.average_sentiment_score or 0) < 0.4:
        issues.append({
            "type": "⚠️ Baixo Score de Sentimento",
            "severity": "MEDIUM",
            "description": f"Score de sentimento em {latest_analysis.average_sentiment_score or 0:.2f}",
            "recommendation": "Revisar qualidade do conteúdo e engajamento com audiência"
        })
    
    if not latest_analysis.top_topics or len(latest_analysis.top_topics) == 0:
        issues.append({
            "type": "⚠️ Falta de Nicho Definido",
            "severity": "MEDIUM",
            "description": "Creator não possui tópicos bem definidos",
            "recommendation": "Focar em conteúdo mais segmentado"
        })
    
    return {
        "creator": creator_username,
        "total_issues": len(issues),
        "issues": issues if issues else [{"message": "✅ Nenhum problema detectado"}]
    }
    
    return {
        "creator": creator_username,
        "total_issues": len(issues),
        "issues": issues if issues else [{"message": "✅ Nenhum problema detectado"}]
    }


# ============================================================
# CENÁRIO 02: DESCOBRIR NOVOS CREATORS
# ============================================================

@router.post("/discover-creators", response_model=List[DiscoveryResult])
async def discover_creators(
    request: DiscoveryRequest,
    db: Session = Depends(get_db_session)
):
    """
    Cenário 02: Descobrir novos creators que combinam com a empresa
    
    Fluxo:
    1. Buscar creators em potencial (no BD ou scrape público)
    2. Analisar cada um com sentimento + semântica
    3. Calcular compatibilidade com objetivos da empresa
    4. Rankear por score de compatibilidade
    5. Retornar top N recomendações
    
    - **company_id**: ID da empresa
    - **min_followers**: Mínimo de seguidores
    - **max_followers**: Máximo de seguidores
    - **min_sentiment_score**: Sentimento mínimo desejado
    - **max_results**: Número de recomendações
    """
    
    # Validar empresa
    company = db.query(Company).filter(Company.id == request.company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Empresa não encontrada")
    
    logger.info(
        f"🔍 Buscando novos creators para {company.name} "
        f"(nichos: {company.niches})"
    )
    
    # Buscar influencers existentes no BD
    influencers = (
        db.query(Influencer)
        .filter(
            Influencer.followers >= request.min_followers,
            Influencer.followers <= request.max_followers
        )
        .all()
    )
    
    if not influencers:
        logger.warning("Nenhum influencer encontrado com esses critérios")
        return []
    
    logger.info(f"📋 Avaliando {len(influencers)} creators potenciais...")
    
    discovered = []
    
    for influencer in influencers:
        # Buscar análise mais recente
        analysis = (
            db.query(InfluencerAnalysis)
            .filter(InfluencerAnalysis.influencer_id == influencer.id)
            .order_by(InfluencerAnalysis.created_at.desc())
            .first()
        )
        
        # Se não tem análise, fazer uma
        if not analysis:
            logger.debug(f"Analisando novo creator: @{influencer.username}")
            try:
                scraper = get_scraper()
                data = scraper.scrape_influencer(influencer.username)
                
                # Atualizar influencer
                influencer.followers = data['profile']['follower_count']
                influencer.bio = data['profile'].get('bio', '')
                db.commit()
                
                # Analisar
                analysis_data = {
                    'username': influencer.username,
                    'posts': data['posts']
                }
                analysis_service = AnalysisService(db)
                analysis = analysis_service.analyze_influencer(
                    influencer.username
                )
            except Exception as e:
                logger.error(f"Erro ao analisar @{influencer.username}: {e}")
                continue
        
        # Validar dados mínimos
        if not analysis or not analysis.top_topics:
            continue
        
        # Calcular score de sentimento
        total_sentiments = analysis.positive_count + analysis.negative_count + analysis.neutral_count
        if total_sentiments > 0:
            sentiment_score = analysis.positive_count / total_sentiments
        else:
            sentiment_score = 0.5
        
        # Filtrar por sentimento
        if sentiment_score < request.min_sentiment_score:
            continue
        
        # Calcular score de compatibilidade (usando matching service)
        semantic_score = MatchingService.calculate_semantic_similarity(
            analysis.top_topics or [],
            company.niches or []
        )
        
        engagement_score = MatchingService.calculate_engagement_score(
            analysis.average_sentiment_score or 0
        )
        
        overall_score = MatchingService.calculate_match_score(
            semantic_score,
            sentiment_score,
            engagement_score
        )
        
        # Incluir se score > 0.5
        if overall_score > 0.5:
            discovered.append({
                "creator_username": influencer.username,
                "followers": influencer.followers or 0,
                "match_score": round(overall_score, 2),
                "sentiment_score": round(sentiment_score, 2),
                "semantic_score": round(semantic_score, 2),
                "main_topics": analysis.top_topics or [],
                "recommendation_reason": (
                    f"Alinhado com {company.name} em tópicos: "
                    f"{', '.join((analysis.top_topics or [])[:3])}. "
                    f"Sentimento positivo em {sentiment_score*100:.0f}%"
                )
            })
    
    # Ordenar por score
    discovered.sort(key=lambda x: x["match_score"], reverse=True)
    
    # Retornar top N
    result = discovered[:request.max_results]
    
    logger.info(f"✅ {len(result)} creators descobertos")
    
    return result


@router.post("/discover-creators/{company_id}/auto-scan")
async def auto_scan_creators(
    company_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db_session)
):
    """
    Scan automático de múltiplos creators em paralelo
    
    Agenda varredura em background para não bloquear request
    """
    
    company = db.query(Company).filter(Company.id == company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Empresa não encontrada")
    
    # Agendar scan
    background_tasks.add_task(
        _background_scan_creators,
        company_id,
        db
    )
    
    return {
        "status": "queued",
        "message": f"Scan agendado para {company.name}",
        "company_id": company_id
    }


async def _background_scan_creators(company_id: str, db: Session):
    """Background task para scan de creators"""
    
    from backend.database.database import SessionLocal
    
    db = SessionLocal()
    try:
        company = db.query(Company).filter(Company.id == company_id).first()
        logger.info(f"🔍 Background scan iniciado para {company.name}")
        
        # Descobrir creators
        request = DiscoveryRequest(
            company_id=company_id,
            max_results=20
        )
        
        # Implementar lógica aqui
        logger.info(f"✅ Background scan concluído")
    finally:
        db.close()
