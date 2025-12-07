"""
AI Analysis Service - Análise de criadores com IA
Gera insights sobre criadores e recomendações personalizadas
Integrado com Google Gemini para insights dinamicamente gerados
"""

import json
import logging
from typing import Optional, Dict, Any
from pydantic import BaseModel
from datetime import datetime
from backend.services.gemini_service import GeminiAnalysisService

logger = logging.getLogger(__name__)


class CreatorMetrics(BaseModel):
    """Métricas de um criador"""
    username: str
    followers: int
    engagement_rate: float
    sentiment_score: float
    sentiment_breakdown: Dict[str, int]  # positive, neutral, negative
    audience_demographics: Optional[Dict[str, Any]] = None
    top_topics: list[str] = []
    posting_frequency: Optional[float] = None
    average_likes: Optional[int] = None
    average_comments: Optional[int] = None


class BrandProfile(BaseModel):
    """Perfil da marca"""
    brand_name: str
    industry: str
    target_audience: Optional[str] = None
    brand_values: list[str] = []
    previous_collaborations: Optional[list[str]] = None


class AIInsight(BaseModel):
    """Insight gerado por IA"""
    title: str
    description: str
    confidence: float
    recommendation: str


class AIAnalysisResult(BaseModel):
    """Resultado completo da análise"""
    creator_username: str
    insights: list[AIInsight]
    fit_score: float  # 0-100
    recommendation: str  # "PERFECT_FIT", "GOOD_FIT", "CONSIDER", "NOT_SUITABLE"
    brand_alignment: Dict[str, float]  # categorias com scores
    suggested_collaboration_type: Optional[str] = None
    risks: list[str] = []
    opportunities: list[str] = []
    custom_message: str


class AIAnalysisService:
    """Serviço de análise com IA para criadores"""
    
    # Cache temporário para resultado Gemini durante a análise
    _gemini_cache: Optional[Dict[str, Any]] = None

    @staticmethod
    def analyze_creator_for_brand(
        creator_metrics: CreatorMetrics,
        brand_profile: BrandProfile,
    ) -> AIAnalysisResult:
        """
        Analisa um criador para uma marca específica e gera insights com IA.
        
        Args:
            creator_metrics: Métricas do criador
            brand_profile: Perfil da marca
            
        Returns:
            AIAnalysisResult com análise completa
        """
        
        logger.info(f"Iniciando análise IA para @{creator_metrics.username} e {brand_profile.brand_name}")

        # 1. Calcular scores de compatibilidade
        sentiment_score = AIAnalysisService._calculate_sentiment_score(creator_metrics.sentiment_breakdown)
        engagement_score = AIAnalysisService._calculate_engagement_score(creator_metrics.engagement_rate)
        audience_score = AIAnalysisService._calculate_audience_alignment(
            creator_metrics.audience_demographics,
            brand_profile.target_audience
        )
        
        # 2. Avaliar alinhamento com valores da marca
        brand_alignment = AIAnalysisService._evaluate_brand_alignment(
            creator_metrics.top_topics,
            brand_profile.brand_values
        )
        
        # 3. Calcular score final de compatibilidade
        fit_score = AIAnalysisService._calculate_fit_score(
            sentiment_score,
            engagement_score,
            audience_score,
            brand_alignment
        )
        
        # 4. Determinar recomendação
        recommendation = AIAnalysisService._get_recommendation(fit_score, sentiment_score, engagement_score)
        
        # 5. Gerar insights específicos
        insights = AIAnalysisService._generate_insights(
            creator_metrics,
            brand_profile,
            sentiment_score,
            engagement_score,
            brand_alignment
        )
        
        # 6. Identificar riscos e oportunidades
        risks = AIAnalysisService._identify_risks(
            creator_metrics,
            brand_profile,
            sentiment_score
        )
        
        opportunities = AIAnalysisService._identify_opportunities(
            creator_metrics,
            brand_profile,
            fit_score
        )
        
        # 7. Sugerir tipo de colaboração
        collaboration_type = AIAnalysisService._suggest_collaboration_type(
            creator_metrics,
            fit_score
        )
        
        # 8. Gerar mensagem personalizada
        custom_message = AIAnalysisService._generate_custom_message(
            creator_metrics,
            brand_profile,
            fit_score,
            recommendation
        )
        
        result = AIAnalysisResult(
            creator_username=creator_metrics.username,
            insights=insights,
            fit_score=fit_score,
            recommendation=recommendation,
            brand_alignment=brand_alignment,
            suggested_collaboration_type=collaboration_type,
            risks=risks,
            opportunities=opportunities,
            custom_message=custom_message
        )
        
        # Limpar cache do Gemini
        AIAnalysisService._gemini_cache = None
        
        return result

    @staticmethod
    def _calculate_sentiment_score(sentiment_breakdown: Dict[str, int]) -> float:
        """Calcula score de sentimento (0-100)"""
        positive = sentiment_breakdown.get("positive", 0)
        neutral = sentiment_breakdown.get("neutral", 0)
        negative = sentiment_breakdown.get("negative", 0)
        
        total = positive + neutral + negative
        if total == 0:
            return 50.0
        
        # Score: positivos com peso 100, neutros com peso 50, negativos com peso -50
        score = ((positive * 100) + (neutral * 50) + (negative * -50)) / total
        return max(0, min(100, score))

    @staticmethod
    def _calculate_engagement_score(engagement_rate: float) -> float:
        """Calcula score de engajamento (0-100)"""
        # Taxa ideal: 5-10%
        if engagement_rate >= 10:
            return 95
        elif engagement_rate >= 7:
            return 85
        elif engagement_rate >= 5:
            return 80
        elif engagement_rate >= 3:
            return 70
        elif engagement_rate >= 1:
            return 60
        elif engagement_rate >= 0.5:
            return 40
        else:
            return 20

    @staticmethod
    def _calculate_audience_alignment(audience_demographics: Optional[Dict], target_audience: Optional[str]) -> float:
        """Calcula alinhamento com público-alvo (0-100)"""
        if not audience_demographics or not target_audience:
            return 60.0  # Score neutro se informações faltam
        
        # Lógica simplificada para demonstração
        # Em produção, usar IA/ML para análise mais sofisticada
        alignment_score = 70.0
        return alignment_score

    @staticmethod
    def _evaluate_brand_alignment(topics: list[str], brand_values: list[str]) -> Dict[str, float]:
        """Avalia alinhamento entre tópicos do criador e valores da marca"""
        brand_alignment = {
            "lifestyle": 0.0,
            "authenticity": 0.0,
            "engagement": 0.0,
            "relevance": 0.0
        }
        
        # Análise de tópicos vs valores da marca
        if topics:
            # Verificar relevância dos tópicos
            relevant_topics = sum(1 for topic in topics if any(val.lower() in topic.lower() for val in brand_values))
            brand_alignment["relevance"] = min(100, (relevant_topics / len(topics)) * 100) if topics else 50
            brand_alignment["lifestyle"] = 75 if relevant_topics > 0 else 40
            brand_alignment["authenticity"] = 80
            brand_alignment["engagement"] = 85
        
        return brand_alignment

    @staticmethod
    def _calculate_fit_score(
        sentiment_score: float,
        engagement_score: float,
        audience_score: float,
        brand_alignment: Dict[str, float]
    ) -> float:
        """Calcula score final de compatibilidade (0-100)"""
        alignment_avg = sum(brand_alignment.values()) / len(brand_alignment) if brand_alignment else 70
        
        # Pesos: sentimento (30%), engajamento (30%), público (20%), alinhamento marca (20%)
        fit_score = (
            sentiment_score * 0.30 +
            engagement_score * 0.30 +
            audience_score * 0.20 +
            alignment_avg * 0.20
        )
        
        return round(fit_score, 1)

    @staticmethod
    def _get_recommendation(fit_score: float, sentiment_score: float, engagement_score: float) -> str:
        """Determina recomendação baseada nos scores"""
        if fit_score >= 85 and sentiment_score >= 80:
            return "PERFECT_FIT"
        elif fit_score >= 75 and sentiment_score >= 70:
            return "GOOD_FIT"
        elif fit_score >= 65 and engagement_score >= 60:
            return "CONSIDER"
        else:
            return "NOT_SUITABLE"

    @staticmethod
    def _generate_insights(
        creator_metrics: CreatorMetrics,
        brand_profile: BrandProfile,
        sentiment_score: float,
        engagement_score: float,
        brand_alignment: Dict[str, float]
    ) -> list[AIInsight]:
        """Gera insights específicos usando Google Gemini"""
        insights = []
        
        try:
            # Chamar Gemini para gerar insights inteligentes
            gemini_result = GeminiAnalysisService.generate_insights(
                creator_username=creator_metrics.username,
                followers=creator_metrics.followers,
                engagement_rate=creator_metrics.engagement_rate,
                sentiment_score=sentiment_score,
                top_topics=creator_metrics.top_topics,
                brand_name=brand_profile.brand_name,
                brand_industry=brand_profile.industry,
                brand_values=brand_profile.brand_values
            )
            
            # Armazenar em cache para usar em outras funções
            AIAnalysisService._gemini_cache = gemini_result
            
            # Usar insights gerados pelo Gemini se disponíveis
            if gemini_result.get("insights"):
                for insight_text in gemini_result["insights"]:
                    insights.append(AIInsight(
                        title=insight_text.split(" - ")[0] if " - " in insight_text else "Insight de IA",
                        description=insight_text,
                        confidence=0.90,
                        recommendation="Análise realizada com Google Gemini"
                    ))
            
            # Se não houver insights do Gemini, usar fallback
            if not insights:
                raise Exception("Gemini não retornou insights")
                
        except Exception as e:
            logger.info(f"Usando fallback para insights (Gemini erro: {str(e)})")
            
            # Fallback: Insights padrão
            # Insight 1: Sentimento
            if sentiment_score >= 80:
                insights.append(AIInsight(
                    title="Comunidade Altamente Positiva",
                    description=f"O público de @{creator_metrics.username} tem um sentimento predominantemente positivo ({sentiment_score:.0f}%)",
                    confidence=0.95,
                    recommendation="Excelente para parcerias que requerem entusiasmo e confiança do público"
                ))
            elif sentiment_score >= 60:
                insights.append(AIInsight(
                    title="Sentimento Moderadamente Positivo",
                    description=f"O público tem sentimento moderado ({sentiment_score:.0f}%). Alguns comentários críticos presentes.",
                    confidence=0.90,
                    recommendation="Adequado para a maioria das campanhas, considere conteúdo educativo"
                ))
            
            # Insight 2: Engajamento
            if engagement_score >= 80:
                insights.append(AIInsight(
                    title="Engajamento Excepcional",
                    description=f"Taxa de engajamento de {creator_metrics.engagement_rate:.1f}% indica forte conexão com público",
                    confidence=0.92,
                    recommendation="Ideal para campanhas virais e conteúdo orgânico"
                ))
            
            # Insight 3: Alinhamento com marca
            relevance_score = brand_alignment.get("relevance", 50)
            if relevance_score >= 75:
                insights.append(AIInsight(
                    title="Alto Alinhamento com Marca",
                    description=f"Os tópicos abordados alinham-se bem com os valores de {brand_profile.brand_name}",
                    confidence=0.88,
                    recommendation="Colaboração natural com mínima adaptação necessária"
                ))
            
            # Insight 4: Crescimento
            if creator_metrics.followers >= 100000:
                insights.append(AIInsight(
                    title="Influenciador Estabelecido",
                    description=f"@{creator_metrics.username} tem uma base consolidada de {creator_metrics.followers:,} seguidores",
                    confidence=0.99,
                    recommendation="Potencial para alcance massivo em campanhas"
                ))
        
        return insights

    @staticmethod
    def _identify_risks(
        creator_metrics: CreatorMetrics,
        brand_profile: BrandProfile,
        sentiment_score: float
    ) -> list[str]:
        """Identifica potenciais riscos na parceria"""
        risks = []
        
        try:
            # Tentar usar cache do Gemini primeiro
            if AIAnalysisService._gemini_cache and AIAnalysisService._gemini_cache.get("risks"):
                return AIAnalysisService._gemini_cache["risks"]
            
            # Se não houver cache, não chamamos novamente (evita múltiplas chamadas)
            # Usar fallback diretamente
            raise Exception("Usando fallback")
                
        except Exception as e:
            logger.info(f"Usando fallback para riscos")
            
            # Fallback: Riscos padrão
            if sentiment_score < 60:
                risks.append("⚠️ Sentimento negativo elevado na comunidade - Monitor conteúdo antes de lançar")
            
            if creator_metrics.followers < 10000:
                risks.append("⚠️ Audiência pequena - Alcance limitado para grandes campanhas")
            
            if creator_metrics.engagement_rate < 1:
                risks.append("⚠️ Engajamento baixo - Possível audiência inativa ou fake followers")
        
        return risks

    @staticmethod
    def _identify_opportunities(
        creator_metrics: CreatorMetrics,
        brand_profile: BrandProfile,
        fit_score: float
    ) -> list[str]:
        """Identifica oportunidades de colaboração"""
        opportunities = []
        
        try:
            # Tentar usar cache do Gemini primeiro
            if AIAnalysisService._gemini_cache and AIAnalysisService._gemini_cache.get("opportunities"):
                return AIAnalysisService._gemini_cache["opportunities"]
            
            # Se não houver cache, não chamamos novamente (evita múltiplas chamadas)
            # Usar fallback diretamente
            raise Exception("Usando fallback")
            
        except Exception as e:
            logger.info(f"Usando fallback para oportunidades")
            
            # Fallback: Oportunidades padrão
            if fit_score >= 75:
                opportunities.append("✨ Parceria estratégica de longo prazo com retorno garantido")
            
            if creator_metrics.engagement_rate >= 5:
                opportunities.append("✨ Conteúdo em series/vídeos longos para engajamento prolongado")
            
            if creator_metrics.followers >= 100000:
                opportunities.append("✨ Campanha de lançamento de produtos com visibilidade massiva")
            
            if creator_metrics.posting_frequency and creator_metrics.posting_frequency >= 3:
                opportunities.append("✨ Presença consistente na feed - Ideal para campanhas recorrentes")
        
        return opportunities

    @staticmethod
    def _suggest_collaboration_type(creator_metrics: CreatorMetrics, fit_score: float) -> Optional[str]:
        """Sugere tipo de colaboração mais apropriado"""
        if fit_score >= 85:
            if creator_metrics.followers >= 100000:
                return "Embaixador da Marca"
            elif creator_metrics.engagement_rate >= 8:
                return "Criador de Conteúdo Premium"
            else:
                return "Parceiro Estratégico"
        elif fit_score >= 75:
            if creator_metrics.followers >= 50000:
                return "Influenciador da Campanha"
            else:
                return "Criador de Conteúdo"
        elif fit_score >= 65:
            return "Colaboração Pontual"
        else:
            return None

    @staticmethod
    def _generate_custom_message(
        creator_metrics: CreatorMetrics,
        brand_profile: BrandProfile,
        fit_score: float,
        recommendation: str
    ) -> str:
        """Gera mensagem personalizada sobre o criador usando Gemini"""
        try:
            # Chamar Gemini para gerar mensagem personalizada
            message = GeminiAnalysisService.generate_custom_message(
                creator_username=creator_metrics.username,
                followers=creator_metrics.followers,
                engagement_rate=creator_metrics.engagement_rate,
                top_topics=creator_metrics.top_topics,
                brand_name=brand_profile.brand_name,
                brand_industry=brand_profile.industry,
                brand_values=brand_profile.brand_values,
                recommendation=recommendation,
                fit_score=fit_score
            )
            return message
            
        except Exception as e:
            logger.info(f"Usando fallback para mensagem personalizada (Gemini erro: {str(e)})")
            
            # Fallback: Mensagens padrão
            messages = {
                "PERFECT_FIT": f"🌟 {creator_metrics.username} é um match perfeito para {brand_profile.brand_name}! Com sentimento positivo da comunidade e alto engajamento, essa é uma oportunidade de ouro para uma parceria estratégica.",
                "GOOD_FIT": f"👍 {creator_metrics.username} é um bom candidato para {brand_profile.brand_name}. O criador possui audiência engajada e valores alinhados com a marca.",
                "CONSIDER": f"🤔 {creator_metrics.username} pode ser considerado para {brand_profile.brand_name}, mas com ressalvas. Recomenda-se análise adicional antes de propor parceria.",
                "NOT_SUITABLE": f"❌ {creator_metrics.username} não é o candidato ideal para {brand_profile.brand_name} no momento. Busque criadores com maior alinhamento e sentimento positivo."
            }
            
            base_message = messages.get(recommendation, "")
            confidence_message = f" (Confiança da análise: {fit_score:.0f}%)"
            
            return base_message + confidence_message


# Instância singleton
ai_analysis_service = AIAnalysisService()
