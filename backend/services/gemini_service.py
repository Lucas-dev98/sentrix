"""
Google Gemini AI Service
Serviço de integração com Google Gemini para análise de criadores e marcas
"""

import json
import logging
from typing import Optional, List, Dict, Any
import google.generativeai as genai
from backend.config import settings

logger = logging.getLogger(__name__)

# Configurar API key do Gemini
GEMINI_API_KEY = settings.GEMINI_API_KEY
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)


class GeminiAnalysisService:
    """Serviço para usar Google Gemini na análise de criadores"""
    
    @staticmethod
    def generate_insights(
        creator_username: str,
        followers: int,
        engagement_rate: float,
        sentiment_score: float,
        top_topics: List[str],
        brand_name: str,
        brand_industry: str,
        brand_values: List[str]
    ) -> Dict[str, Any]:
        """
        Usa Gemini para gerar insights personalizados sobre compatibilidade.
        
        Args:
            creator_username: Nome do criador
            followers: Número de seguidores
            engagement_rate: Taxa de engajamento (%)
            sentiment_score: Score de sentimento (0-100)
            top_topics: Tópicos principais do criador
            brand_name: Nome da marca
            brand_industry: Indústria da marca
            brand_values: Valores da marca
            
        Returns:
            Dict com insights, opportunities e risks
        """
        
        if not GEMINI_API_KEY:
            logger.warning("Gemini API key não configurada. Usando resposta padrão.")
            return {
                "insights": [],
                "opportunities": [],
                "risks": [],
                "message": "IA não disponível. Configure GEMINI_API_KEY."
            }
        
        try:
            model = genai.GenerativeModel("gemini-2.5-flash")
            
            prompt = f"""
Você é um especialista em marketing de influência. Analise a compatibilidade entre um criador e uma marca.

DADOS DO CRIADOR:
- Username: @{creator_username}
- Seguidores: {followers:,}
- Taxa de Engajamento: {engagement_rate}%
- Score de Sentimento: {sentiment_score}%
- Tópicos Principais: {', '.join(top_topics)}

DADOS DA MARCA:
- Nome: {brand_name}
- Indústria: {brand_industry}
- Valores: {', '.join(brand_values)}

Forneça uma análise em JSON com os seguintes campos:
1. "insights": Array de 2-3 insights principais (máx 150 chars cada)
2. "opportunities": Array de 2-3 oportunidades de parceria (máx 150 chars cada). OBRIGATÓRIO: Sempre retorne pelo menos 1.
3. "risks": Array de riscos potenciais, se houver (máx 150 chars cada). Pode estar vazio se não houver riscos.
4. "collaboration_type": Tipo de colaboração recomendado
5. "summary": Resumo executivo da análise (máx 200 chars)

Responda APENAS com JSON válido, sem markdown ou explicações extras.
Exemplo de oportunidades esperadas:
- "Potencial para campanhas de lifestyle com alto engajamento"
- "Público alinhado com valores de performance"
- "Ideal para parcerias em conteúdo de longa duração"
"""
            
            response = model.generate_content(prompt)
            
            # Parsear resposta JSON
            response_text = response.text.strip()
            
            # Remover markdown code blocks se houver
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.startswith("```"):
                response_text = response_text[3:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]
            
            result = json.loads(response_text.strip())
            
            logger.info(f"Gemini análise gerada para @{creator_username} → {brand_name}")
            
            return {
                "insights": result.get("insights", []),
                "opportunities": result.get("opportunities", []),
                "risks": result.get("risks", []),
                "collaboration_type": result.get("collaboration_type", "Colaboração Customizada"),
                "summary": result.get("summary", ""),
                "source": "gemini"
            }
            
        except json.JSONDecodeError as e:
            logger.error(f"Erro ao parsear JSON do Gemini: {str(e)}")
            return {
                "insights": [],
                "opportunities": [],
                "risks": [],
                "message": "Erro ao processar resposta da IA"
            }
        except Exception as e:
            logger.error(f"Erro ao chamar Gemini API: {str(e)}")
            return {
                "insights": [],
                "opportunities": [],
                "risks": [],
                "message": f"Erro na IA: {str(e)}"
            }
    
    @staticmethod
    def generate_custom_message(
        creator_username: str,
        followers: int,
        engagement_rate: float,
        top_topics: List[str],
        brand_name: str,
        brand_industry: str,
        brand_values: List[str],
        recommendation: str,
        fit_score: float
    ) -> str:
        """
        Usa Gemini para gerar mensagem personalizada.
        
        Args:
            creator_username: Nome do criador
            followers: Número de seguidores
            engagement_rate: Taxa de engajamento
            top_topics: Tópicos do criador
            brand_name: Nome da marca
            brand_industry: Indústria da marca
            brand_values: Valores da marca
            recommendation: Recomendação (PERFECT_FIT, GOOD_FIT, CONSIDER, NOT_SUITABLE)
            fit_score: Score de compatibilidade (0-100)
            
        Returns:
            Mensagem personalizada gerada pela IA
        """
        
        if not GEMINI_API_KEY:
            return f"Análise de compatibilidade entre @{creator_username} e {brand_name}"
        
        try:
            model = genai.GenerativeModel("gemini-2.5-flash")
            
            prompt = f"""
Gere uma mensagem breve e profissional (máx 200 chars) sobre a compatibilidade entre um criador e marca.

CRIADOR:
- Username: @{creator_username}
- Seguidores: {followers:,}
- Taxa de Engajamento: {engagement_rate}%
- Tópicos: {', '.join(top_topics)}

MARCA:
- Nome: {brand_name}
- Indústria: {brand_industry}
- Valores: {', '.join(brand_values)}

ANÁLISE:
- Score de Compatibilidade: {fit_score}%
- Recomendação: {recommendation}

Gere uma mensagem útil, motivadora e actionable que recomende ou não essa parceria.
A mensagem deve ser profissional e clara. Apenas a mensagem, sem explicações ou formatação especial.
"""
            
            response = model.generate_content(prompt)
            message = response.text.strip()
            
            # Adicionar score no final
            final_message = f"{message} (Score: {fit_score:.0f}%)"
            
            # Limitar a 250 caracteres
            if len(final_message) > 250:
                final_message = final_message[:247] + "..."
            
            return final_message
            
        except Exception as e:
            logger.error(f"Erro ao gerar mensagem customizada: {str(e)}")
            return f"Compatibilidade: {fit_score}% - {recommendation}"
