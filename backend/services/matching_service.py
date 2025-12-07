"""
Matching Service
Calcula matches entre influenciadores e empresas
"""

from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from backend.database.models import (
    InfluencerAnalysis, Company, InfluencerCompanyMatch, Influencer
)
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class MatchingService:
    """Serviço para calcular matches entre influenciadores e empresas"""
    
    @staticmethod
    def calculate_semantic_similarity(
        influencer_topics: List[str],
        company_niches: List[str]
    ) -> float:
        """
        Calcula similaridade semântica entre tópicos do influenciador
        e nichos da empresa
        
        Returns: score 0-1
        """
        if not company_niches or not influencer_topics:
            return 0.0
        
        # Contar interseção (case-insensitive)
        intersection = 0
        for topic in influencer_topics:
            for niche in company_niches:
                if isinstance(topic, str) and isinstance(niche, str):
                    if (niche.lower() in topic.lower() or 
                        topic.lower() in niche.lower() or
                        niche.lower() == topic.lower()):
                        intersection += 1
                        break
        
        return min(intersection / len(company_niches), 1.0)
    
    @staticmethod
    def calculate_engagement_score(avg_engagement_rate: Optional[float]) -> float:
        """
        Normalize engagement rate to 0-1 score
        
        Engajamento típico é 2-5%, excelente é 10%+
        """
        if not avg_engagement_rate or avg_engagement_rate < 0:
            return 0.0
        
        # Converter percentual para decimal se necessário
        rate = avg_engagement_rate / 100 if avg_engagement_rate > 1 else avg_engagement_rate
        
        return min(rate / 0.05, 1.0)
    
    @staticmethod
    def calculate_match_score(
        semantic_score: float,
        sentiment_score: float,
        engagement_score: float,
        weights: Optional[Dict[str, float]] = None
    ) -> float:
        """
        Calcula score geral ponderado
        
        Pesos padrão: Semântica (40%) + Sentimento (40%) + Engajamento (20%)
        """
        if weights is None:
            weights = {
                'semantic': 0.4,
                'sentiment': 0.4,
                'engagement': 0.2,
            }
        
        return (
            semantic_score * weights['semantic'] +
            sentiment_score * weights['sentiment'] +
            engagement_score * weights['engagement']
        )
    
    @staticmethod
    def generate_match_reason(
        influencer: InfluencerAnalysis,
        company: Company,
        scores: Dict
    ) -> str:
        """Gera descrição legível do match"""
        
        topics_list = influencer.main_topics if isinstance(influencer.main_topics, list) else []
        topics = ", ".join(topics_list[:3]) if topics_list else "diversos"
        
        return (
            f"Influenciador @{influencer.username} alinhado com {company.name} "
            f"em tópicos: {topics}. "
            f"Score semântico: {scores.get('semantic', 0)*100:.0f}%, "
            f"Sentimento: {scores.get('sentiment', 0)*100:.0f}%"
        )
    
    @staticmethod
    def generate_suggestions(
        influencer: InfluencerAnalysis,
        company: Company
    ) -> List[str]:
        """Gera sugestões personalizadas de melhorias"""
        suggestions = []
        
        # Analisar sentimento
        if influencer.positive_percentage is not None:
            if influencer.positive_percentage < 70:
                suggestions.append(
                    "📈 Aumentar conteúdo positivo e mais engajante com audiência"
                )
            
            if (influencer.negative_percentage or 0) > 30:
                suggestions.append(
                    "⚠️ Reduzir conteúdo controverso ou negativo"
                )
        
        # Analisar tópicos
        company_niches = company.niches if isinstance(company.niches, list) else []
        influencer_topics = influencer.main_topics if isinstance(influencer.main_topics, list) else []
        
        missing_niches = set(company_niches) - set(influencer_topics)
        for niche in list(missing_niches)[:2]:  # Máximo 2 sugestões
            suggestions.append(
                f"🏷️  Incorporar mais conteúdo sobre '{niche}' para alinhar com {company.name}"
            )
        
        # Analisar engajamento
        if influencer.avg_engagement_rate is not None:
            engagement = influencer.avg_engagement_rate
            # Converter se necessário
            if engagement > 1:
                engagement = engagement / 100
            
            if engagement < 0.02:  # < 2%
                suggestions.append(
                    "💬 Aumentar interação com seguidores (responder comentários)"
                )
        
        return suggestions if suggestions else ["✅ Perfil bem alinhado! Continue assim"]
    
    @staticmethod
    def find_matches_for_company(
        db: Session,
        company: Company,
        min_score: float = 0.6
    ) -> List[Dict]:
        """
        Encontra influenciadores compatíveis com uma empresa
        
        Returns: Lista de matches com scores
        """
        
        matches = []
        
        # Buscar influenciadores com análises
        influencers = db.query(Influencer).all()
        
        for influencer in influencers:
            # Pegar a análise mais recente
            analysis = (
                db.query(InfluencerAnalysis)
                .filter(InfluencerAnalysis.influencer_id == influencer.id)
                .order_by(InfluencerAnalysis.created_at.desc())
                .first()
            )
            
            # Skip se não tem análise
            if not analysis:
                logger.debug(f"Pulando {influencer.username}: sem análise")
                continue
            
            # Skip se não tem dados suficientes
            if not analysis.main_topics or analysis.positive_percentage is None:
                logger.debug(f"Pulando {influencer.username}: dados insuficientes")
                continue
            
            # Calcular scores
            semantic_score = MatchingService.calculate_semantic_similarity(
                analysis.main_topics,
                company.niches if isinstance(company.niches, list) else []
            )
            
            sentiment_score = (analysis.positive_percentage / 100.0) if analysis.positive_percentage else 0.0
            
            engagement_score = MatchingService.calculate_engagement_score(
                analysis.avg_engagement_rate or 0.0
            )
            
            overall_score = MatchingService.calculate_match_score(
                semantic_score,
                sentiment_score,
                engagement_score
            )
            
            # Incluir se score > threshold
            if overall_score >= min_score:
                match = {
                    'influencer': influencer,
                    'analysis': analysis,
                    'scores': {
                        'semantic': semantic_score,
                        'sentiment': sentiment_score,
                        'engagement': engagement_score,
                        'overall': overall_score,
                    },
                    'reason': MatchingService.generate_match_reason(
                        analysis, company, {
                            'semantic': semantic_score,
                            'sentiment': sentiment_score,
                        }
                    ),
                    'suggestions': MatchingService.generate_suggestions(analysis, company)
                }
                matches.append(match)
        
        # Ordenar por score overall (descendente)
        matches.sort(key=lambda x: x['scores']['overall'], reverse=True)
        
        logger.info(f"✅ Encontrados {len(matches)} matches para {company.name}")
        
        return matches
    
    @staticmethod
    def save_matches(
        db: Session,
        company: Company,
        matches: List[Dict]
    ) -> List[InfluencerCompanyMatch]:
        """Salva matches no banco de dados"""
        
        saved_matches = []
        
        for match_data in matches:
            influencer = match_data['influencer']
            scores = match_data['scores']
            
            # Verificar se já existe
            existing = db.query(InfluencerCompanyMatch).filter(
                InfluencerCompanyMatch.influencer_id == influencer.id,
                InfluencerCompanyMatch.company_id == company.id
            ).first()
            
            if existing:
                # Atualizar
                existing.semantic_match_score = scores['semantic']
                existing.sentiment_score = scores['sentiment']
                existing.engagement_score = scores['engagement']
                existing.overall_match_score = scores['overall']
                existing.match_reason = match_data['reason']
                existing.suggested_improvements = match_data['suggestions']
                existing.updated_at = datetime.utcnow()
                db.commit()
                saved_matches.append(existing)
                logger.debug(f"Atualizado match: {influencer.username} ↔ {company.name}")
            else:
                # Criar novo
                new_match = InfluencerCompanyMatch(
                    influencer_id=influencer.id,
                    company_id=company.id,
                    semantic_match_score=scores['semantic'],
                    sentiment_score=scores['sentiment'],
                    engagement_score=scores['engagement'],
                    overall_match_score=scores['overall'],
                    match_reason=match_data['reason'],
                    suggested_improvements=match_data['suggestions'],
                    status='suggested'
                )
                db.add(new_match)
                db.flush()
                saved_matches.append(new_match)
                logger.debug(f"Criado novo match: {influencer.username} ↔ {company.name}")
        
        db.commit()
        logger.info(f"✅ {len(saved_matches)} matches salvos para empresa {company.name}")
        
        return saved_matches


if __name__ == "__main__":
    # Teste
    print("🧪 Testando Matching Service...\n")
    
    # Teste 1: Similaridade semântica
    topics = ["fashion", "lifestyle", "sustentabilidade"]
    niches = ["moda", "lifestyle"]
    score = MatchingService.calculate_semantic_similarity(topics, niches)
    print(f"✅ Similaridade semântica: {score*100:.1f}%")
    
    # Teste 2: Engagement score
    engagement = 0.03  # 3%
    score = MatchingService.calculate_engagement_score(engagement)
    print(f"✅ Engagement score (3%): {score:.2f}")
    
    # Teste 3: Match score geral
    match_score = MatchingService.calculate_match_score(0.8, 0.9, 0.6)
    print(f"✅ Match score geral: {match_score:.2f}")
    
    print("\n🎉 Matching Service funcionando perfeitamente!")
