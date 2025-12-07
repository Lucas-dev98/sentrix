"""
FastAPI Routes - AI Analysis Endpoints
Endpoints para análise de criadores com IA
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import logging
from backend.services.ai_analysis import (
    AIAnalysisService,
    CreatorMetrics,
    BrandProfile,
    AIAnalysisResult
)

logger = logging.getLogger(__name__)

# Criar router
router = APIRouter(
    prefix="/api/ai",
    tags=["AI Analysis"]
)


# ============================================================================
# MODELOS DE REQUEST/RESPONSE
# ============================================================================

class AnalyzeCreatorRequest(BaseModel):
    """Request para análise de criador"""
    creator_username: str
    followers: int
    engagement_rate: float
    sentiment_score: float
    sentiment_breakdown: Dict[str, int]  # {"positive": 70, "neutral": 20, "negative": 10}
    audience_demographics: Optional[Dict[str, Any]] = None
    top_topics: List[str] = []
    posting_frequency: Optional[float] = None
    average_likes: Optional[int] = None
    average_comments: Optional[int] = None


class BrandProfileRequest(BaseModel):
    """Request com perfil da marca"""
    brand_name: str
    industry: str
    target_audience: Optional[str] = None
    brand_values: List[str] = []
    previous_collaborations: Optional[List[str]] = None


class AnalyzeCreatorForBrandRequest(BaseModel):
    """Request completo para análise de criador + marca"""
    creator: AnalyzeCreatorRequest
    brand: BrandProfileRequest


# ============================================================================
# ENDPOINTS
# ============================================================================

@router.post(
    "/analyze-creator",
    response_model=AIAnalysisResult,
    summary="Analisar criador para marca",
    description="Gera análise com IA sobre compatibilidade de um criador com uma marca"
)
def analyze_creator_for_brand(request: AnalyzeCreatorForBrandRequest):
    """
    Analisa um criador específico para uma marca e gera insights com IA.
    
    Args:
        request: Dados do criador e marca para análise
        
    Returns:
        AIAnalysisResult com análise completa, fit score e recomendações
    """
    
    try:
        logger.info(f"Iniciando análise IA: @{request.creator.creator_username} → {request.brand.brand_name}")
        
        # Converter requests para modelos do serviço
        creator_metrics = CreatorMetrics(
            username=request.creator.creator_username,
            followers=request.creator.followers,
            engagement_rate=request.creator.engagement_rate,
            sentiment_score=request.creator.sentiment_score,
            sentiment_breakdown=request.creator.sentiment_breakdown,
            audience_demographics=request.creator.audience_demographics,
            top_topics=request.creator.top_topics,
            posting_frequency=request.creator.posting_frequency,
            average_likes=request.creator.average_likes,
            average_comments=request.creator.average_comments,
        )
        
        brand_profile = BrandProfile(
            brand_name=request.brand.brand_name,
            industry=request.brand.industry,
            target_audience=request.brand.target_audience,
            brand_values=request.brand.brand_values,
            previous_collaborations=request.brand.previous_collaborations,
        )
        
        # Executar análise
        result = AIAnalysisService.analyze_creator_for_brand(
            creator_metrics=creator_metrics,
            brand_profile=brand_profile
        )
        
        logger.info(f"Análise concluída. Fit Score: {result.fit_score}, Recomendação: {result.recommendation}")
        
        return result
        
    except ValueError as e:
        logger.error(f"Erro na validação: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=f"Erro na validação dos dados: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Erro ao analisar criador: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao processar análise: {str(e)}"
        )


@router.post(
    "/batch-analyze",
    response_model=List[AIAnalysisResult],
    summary="Analisar múltiplos criadores",
    description="Analisa múltiplos criadores para uma marca e retorna ranking"
)
def batch_analyze_creators(requests: List[AnalyzeCreatorForBrandRequest]):
    """
    Analisa múltiplos criadores para uma marca.
    
    Args:
        requests: Lista de criadores e marca para análise
        
    Returns:
        Lista de AIAnalysisResult ordenada por fit score (decrescente)
    """
    
    try:
        logger.info(f"Iniciando análise em batch de {len(requests)} criadores")
        
        results = []
        
        for request in requests:
            creator_metrics = CreatorMetrics(
                username=request.creator.creator_username,
                followers=request.creator.followers,
                engagement_rate=request.creator.engagement_rate,
                sentiment_score=request.creator.sentiment_score,
                sentiment_breakdown=request.creator.sentiment_breakdown,
                audience_demographics=request.creator.audience_demographics,
                top_topics=request.creator.top_topics,
                posting_frequency=request.creator.posting_frequency,
                average_likes=request.creator.average_likes,
                average_comments=request.creator.average_comments,
            )
            
            brand_profile = BrandProfile(
                brand_name=request.brand.brand_name,
                industry=request.brand.industry,
                target_audience=request.brand.target_audience,
                brand_values=request.brand.brand_values,
                previous_collaborations=request.brand.previous_collaborations,
            )
            
            result = AIAnalysisService.analyze_creator_for_brand(
                creator_metrics=creator_metrics,
                brand_profile=brand_profile
            )
            
            results.append(result)
        
        # Ordenar por fit score (decrescente)
        results.sort(key=lambda x: x.fit_score, reverse=True)
        
        logger.info(f"Análise em batch concluída. Top criador: {results[0].creator_username} (Fit: {results[0].fit_score})")
        
        return results
        
    except Exception as e:
        logger.error(f"Erro ao analisar batch: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao processar análise em batch: {str(e)}"
        )


@router.post(
    "/generate-report",
    summary="Gerar relatório de análise",
    description="Gera um relatório em texto sobre compatibilidade do criador"
)
def generate_analysis_report(request: AnalyzeCreatorForBrandRequest):
    """
    Gera um relatório textual completo sobre a análise.
    
    Args:
        request: Dados do criador e marca
        
    Returns:
        Relatório estruturado em texto
    """
    
    try:
        # Executar análise
        creator_metrics = CreatorMetrics(
            username=request.creator.creator_username,
            followers=request.creator.followers,
            engagement_rate=request.creator.engagement_rate,
            sentiment_score=request.creator.sentiment_score,
            sentiment_breakdown=request.creator.sentiment_breakdown,
            audience_demographics=request.creator.audience_demographics,
            top_topics=request.creator.top_topics,
            posting_frequency=request.creator.posting_frequency,
            average_likes=request.creator.average_likes,
            average_comments=request.creator.average_comments,
        )
        
        brand_profile = BrandProfile(
            brand_name=request.brand.brand_name,
            industry=request.brand.industry,
            target_audience=request.brand.target_audience,
            brand_values=request.brand.brand_values,
            previous_collaborations=request.brand.previous_collaborations,
        )
        
        analysis = AIAnalysisService.analyze_creator_for_brand(
            creator_metrics=creator_metrics,
            brand_profile=brand_profile
        )
        
        # Gerar relatório
        report = f"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                    RELATÓRIO DE ANÁLISE IA - INBAZZ                         ║
╚══════════════════════════════════════════════════════════════════════════════╝

📊 CRIADOR ANALISADO
├─ Username: @{analysis.creator_username}
├─ Seguidores: {creator_metrics.followers:,}
├─ Taxa de Engajamento: {creator_metrics.engagement_rate:.1f}%
└─ Score de Sentimento: {creator_metrics.sentiment_score:.0f}%

🎯 MARCA
├─ Nome: {brand_profile.brand_name}
├─ Indústria: {brand_profile.industry}
├─ Público-Alvo: {brand_profile.target_audience or 'Não especificado'}
└─ Valores: {', '.join(brand_profile.brand_values) or 'Não especificados'}

⭐ RESULTADO DA ANÁLISE
├─ Fit Score: {analysis.fit_score:.1f}%
├─ Recomendação: {analysis.recommendation}
├─ Tipo de Colaboração Sugerido: {analysis.suggested_collaboration_type or 'Não recomendado'}
└─ Confiança: 85-95%

📈 ALINHAMENTO COM MARCA
"""
        
        for category, score in analysis.brand_alignment.items():
            bar = "█" * int(score / 10) + "░" * (10 - int(score / 10))
            report += f"├─ {category.capitalize()}: [{bar}] {score:.0f}%\n"
        
        report += f"\n💡 INSIGHTS GERADOS ({len(analysis.insights)} insights)\n"
        for i, insight in enumerate(analysis.insights, 1):
            report += f"""├─ {i}. {insight.title}
│  ├─ {insight.description}
│  ├─ Confiança: {insight.confidence*100:.0f}%
│  └─ Recomendação: {insight.recommendation}
"""
        
        report += f"\n✨ OPORTUNIDADES ({len(analysis.opportunities)} identificadas)\n"
        for opp in analysis.opportunities:
            report += f"├─ {opp}\n"
        
        report += f"\n⚠️  RISCOS ({len(analysis.risks)} identificados)\n"
        if analysis.risks:
            for risk in analysis.risks:
                report += f"├─ {risk}\n"
        else:
            report += "├─ Nenhum risco identificado\n"
        
        report += f"""
📝 MENSAGEM PERSONALIZADA
├─ {analysis.custom_message}

╔══════════════════════════════════════════════════════════════════════════════╗
║                         FIM DO RELATÓRIO                                    ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""
        
        return {
            "report": report,
            "fit_score": analysis.fit_score,
            "recommendation": analysis.recommendation,
            "creator_username": analysis.creator_username
        }
        
    except Exception as e:
        logger.error(f"Erro ao gerar relatório: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao gerar relatório: {str(e)}"
        )
