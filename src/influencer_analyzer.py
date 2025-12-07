"""
Influencer Analysis Pipeline
Integra scraping do Instagram com análise de sentimento e semântica
"""

import sys
from pathlib import Path
from typing import Optional, Dict, List
from dataclasses import dataclass, asdict
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.real_instagram_scraper_v2 import RealInstagramScraperV2, RealInstagramProfile, RealInstagramPost, RealInstagramComment

# === Enums ===
from enum import Enum

class SentimentLabel(str, Enum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"

class TrendLabel(str, Enum):
    IMPROVING = "improving"
    DECLINING = "declining"
    STABLE = "stable"

# === Data Classes for Analysis ===

@dataclass
@dataclass
class SentimentScore:
    label: str
    score: float
    confidence: float
    probabilities: Dict[str, float]

@dataclass
class Keyword:
    word: str
    frequency: int
    tfidf_score: float = 0.0

@dataclass
class Topic:
    name: str
    score: float
    relevance: str = "medium"

@dataclass
class Entity:
    name: str
    type: str
    frequency: int

@dataclass
@dataclass
class SentimentDistribution:
    positive_count: int = 0
    negative_count: int = 0
    neutral_count: int = 0
    total: int = 0
    
    @property
    def positive_percentage(self) -> float:
        return (self.positive_count / self.total * 100) if self.total > 0 else 0
    
    @property
    def negative_percentage(self) -> float:
        return (self.negative_count / self.total * 100) if self.total > 0 else 0
    
    @property
    def neutral_percentage(self) -> float:
        return (self.neutral_count / self.total * 100) if self.total > 0 else 0

@dataclass
@dataclass
class ProcessedComment:
    comment_id: str
    text: str
    author_id: str
    sentiment: 'SentimentAnalysis'
    semantic: 'SemanticAnalysis'
    source_post_id: str
    source_influencer_id: str

@dataclass
class SentimentAnalysis:
    text: str
    sentiment: SentimentScore
    has_sarcasm: bool
    emoji_indicator: str

@dataclass
class SemanticAnalysis:
    text: str
    entities: List[Entity]
    topics: List[Topic]
    keywords: List[Keyword]
    embedding: Optional[List[float]] = None

@dataclass
@dataclass
class TrendDirection:
    direction: TrendLabel
    change_percentage: float

@dataclass
class InfluencerSentimentProfile:
    username: str
    average_sentiment: float
    distribution: SentimentDistribution

@dataclass
class InfluencerAnalysisResult:
    """Resultado completo da análise de influenciador"""
    username: str
    followers: int
    total_posts_analyzed: int
    total_comments_analyzed: int
    
    # Sentimentos
    sentiment_distribution: SentimentDistribution
    sentiment_trend: TrendDirection
    average_sentiment_score: float
    
    # Semântica
    top_brands: Dict[str, int]
    top_products: Dict[str, int]
    top_topics: List[Topic]
    top_keywords: List[Keyword]
    
    # Processamento
    processed_comments: List[ProcessedComment]
    processing_timestamp: str
    processing_time_seconds: float


class InfluencerAnalyzer:
    """Analisa influenciadores coletando dados do Instagram"""
    
    def __init__(self):
        """Inicializa o analisador"""
        self.scraper = RealInstagramScraperV2()
        print("✅ Analisador de influenciadores inicializado")
    
    def analyze_influencer(self, username: str, posts_limit: int = 5, 
                          comments_per_post: int = 30) -> Optional[InfluencerAnalysisResult]:
        """
        Analisa um influenciador completamente
        
        Args:
            username: Nome do influenciador
            posts_limit: Número de posts para analisar
            comments_per_post: Comentários por post
            
        Returns:
            InfluencerAnalysisResult com análise completa
        """
        import time
        start_time = time.time()
        
        print(f"\n{'='*70}")
        print(f"🎯 ANALISANDO INFLUENCIADOR: @{username}")
        print(f"{'='*70}\n")
        
        try:
            # 1. Coletar dados
            print("📊 FASE 1: COLETA DE DADOS")
            print("-" * 70)
            data = self.scraper.get_full_profile_data(
                username=username,
                posts_limit=posts_limit,
                comments_per_post=comments_per_post
            )
            
            if not data:
                print("❌ Erro ao coletar dados")
                return None
            
            profile: RealInstagramProfile = data['profile']
            posts: List[RealInstagramPost] = data.get('posts', [])
            
            # 2. Processar sentimentos
            print(f"\n📈 FASE 2: ANÁLISE DE SENTIMENTO")
            print("-" * 70)
            
            processed_comments = []
            sentiment_scores = []
            positive_count = 0
            negative_count = 0
            neutral_count = 0
            
            for post_idx, post in enumerate(posts, 1):
                print(f"\n   Post {post_idx}/{len(posts)}: {post.id}")
                
                # Analisar caption do post
                caption_sentiment = self._analyze_text_sentiment(post.caption)
                sentiment_scores.append(caption_sentiment.sentiment.score)
                if caption_sentiment.sentiment.label == "positive":
                    positive_count += 1
                elif caption_sentiment.sentiment.label == "negative":
                    negative_count += 1
                else:
                    neutral_count += 1
                
                # Analisar comentários
                for comment_idx, comment in enumerate(post.comments[:comments_per_post], 1):
                    sentiment = self._analyze_text_sentiment(comment.text)
                    sentiment_scores.append(sentiment.sentiment.score)
                    
                    # Análise semântica
                    semantic = self._analyze_text_semantic(comment.text)
                    
                    # Criar ProcessedComment
                    processed = ProcessedComment(
                        comment_id=comment.id,
                        text=comment.text,
                        author_id=comment.author_id,
                        sentiment=sentiment,
                        semantic=semantic,
                        source_post_id=post.id,
                        source_influencer_id=profile.user_id
                    )
                    
                    processed_comments.append(processed)
                    
                    # Update counts
                    if sentiment.sentiment.label.value == "positive":
                        positive_count += 1
                    elif sentiment.sentiment.label.value == "negative":
                        negative_count += 1
                    else:
                        neutral_count += 1
                    
                    if comment_idx % 10 == 0:
                        print(f"      ✓ Processados {comment_idx} comentários")
            
            # 3. Calcular distribuição
            total_comments = len(processed_comments)
            sentiment_distribution = SentimentDistribution(
                positive_count=positive_count,
                negative_count=negative_count,
                neutral_count=neutral_count,
                total=total_comments
            )
            
            print(f"\n   Resumo de Sentimentos:")
            print(f"      • Positivos: {sentiment_distribution.positive_percentage:.1f}%")
            print(f"      • Negativos: {sentiment_distribution.negative_percentage:.1f}%")
            print(f"      • Neutros: {sentiment_distribution.neutral_percentage:.1f}%")
            
            # 4. Análise de tendência
            sentiment_trend = self._calculate_trend(sentiment_scores)
            print(f"      • Tendência: {sentiment_trend.direction.value.upper()}")
            
            # 5. Extrair entidades e tópicos
            print(f"\n🔍 FASE 3: ANÁLISE SEMÂNTICA")
            print("-" * 70)
            
            brands_count = {}
            products_count = {}
            all_keywords = {}
            all_topics = {}
            
            for processed in processed_comments:
                # Contar brands e produtos
                for entity in processed.semantic.entities:
                    if entity.label == "BRAND":
                        brands_count[entity.text] = brands_count.get(entity.text, 0) + 1
                    elif entity.label == "PRODUCT":
                        products_count[entity.text] = products_count.get(entity.text, 0) + 1
                
                # Agregar keywords
                for kw in processed.semantic.keywords:
                    all_keywords[kw.word] = all_keywords.get(kw.word, 0) + kw.frequency
                
                # Agregar tópicos
                for topic in processed.semantic.topics:
                    if topic.name not in all_topics:
                        all_topics[topic.name] = []
                    all_topics[topic.name].append(topic.score)
            
            # Top brands
            top_brands = dict(sorted(brands_count.items(), key=lambda x: x[1], reverse=True)[:5])
            print(f"\n   Top Brands: {list(top_brands.keys())}")
            
            # Top products
            top_products = dict(sorted(products_count.items(), key=lambda x: x[1], reverse=True)[:5])
            print(f"   Top Produtos: {list(top_products.keys())}")
            
            # Top keywords
            top_keywords_list = [
                Keyword(
                    word=word,
                    frequency=count,
                    tfidf_score=min(count / total_comments, 1.0)
                )
                for word, count in sorted(
                    all_keywords.items(),
                    key=lambda x: x[1],
                    reverse=True
                )[:10]
            ]
            print(f"   Top Keywords: {[kw.word for kw in top_keywords_list[:5]]}")
            
            # Top topics
            top_topics_list = [
                Topic(
                    name=topic_name,
                    score=sum(scores) / len(scores),
                    relevance="high" if sum(scores) / len(scores) > 0.7 else "medium"
                )
                for topic_name, scores in sorted(
                    all_topics.items(),
                    key=lambda x: sum(x[1]) / len(x[1]),
                    reverse=True
                )[:10]
            ]
            print(f"   Top Topics: {[t.name for t in top_topics_list[:5]]}")
            
            # 6. Criar resultado final
            processing_time = time.time() - start_time
            
            result = InfluencerAnalysisResult(
                username=username,
                followers=profile.followers,
                total_posts_analyzed=len(posts),
                total_comments_analyzed=total_comments,
                sentiment_distribution=sentiment_distribution,
                sentiment_trend=sentiment_trend,
                average_sentiment_score=sum(sentiment_scores) / len(sentiment_scores) if sentiment_scores else 0.5,
                top_brands=top_brands,
                top_products=top_products,
                top_topics=top_topics_list,
                top_keywords=top_keywords_list,
                processed_comments=processed_comments,
                processing_timestamp=datetime.now().isoformat(),
                processing_time_seconds=processing_time
            )
            
            return result
            
        except Exception as e:
            print(f"❌ Erro na análise: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _analyze_text_sentiment(self, text: str) -> SentimentAnalysis:
        """Analisa sentimento de um texto"""
        # Análise simplificada (sem BERT)
        positive_words = ['adorei', 'amei', 'incrível', 'perfeito', 'ótimo', 'bom', 'melhor', 'legal']
        negative_words = ['ruim', 'horrível', 'decepção', 'pior', 'péssimo', 'não gostei', 'fraco']
        
        text_lower = text.lower()
        
        pos_count = sum(1 for word in positive_words if word in text_lower)
        neg_count = sum(1 for word in negative_words if word in text_lower)
        
        if pos_count > neg_count:
            label = SentimentLabel.POSITIVE
            score = min(0.5 + (pos_count * 0.15), 1.0)
        elif neg_count > pos_count:
            label = SentimentLabel.NEGATIVE
            score = max(0.5 - (neg_count * 0.15), 0.0)
        else:
            label = SentimentLabel.NEUTRAL
            score = 0.5
        
        sentiment_score = SentimentScore(
            label=label,
            score=score,
            confidence=0.7 + (abs(pos_count - neg_count) * 0.05),
            probabilities={
                "positive": score if label == SentimentLabel.POSITIVE else (1 - score) / 2,
                "negative": score if label == SentimentLabel.NEGATIVE else (1 - score) / 2,
                "neutral": 1 - score if label != SentimentLabel.NEUTRAL else score
            }
        )
        
        return SentimentAnalysis(
            text=text,
            sentiment=sentiment_score,
            has_sarcasm=False,
            emoji_indicator="positive" if label == SentimentLabel.POSITIVE else ("negative" if label == SentimentLabel.NEGATIVE else "neutral")
        )
    
    def _analyze_text_semantic(self, text: str) -> SemanticAnalysis:
        """Análise semântica simplificada"""
        # Extração de entidades (mock)
        entities = []
        brand_keywords = ['nike', 'adidas', 'puma', 'gucci', 'natura', 'tesla', 'apple', 'samsung']
        product_keywords = ['tenis', 'produto', 'marca', 'maquiagem', 'roupa', 'carro', 'telefone']
        
        for brand in brand_keywords:
            if brand in text.lower():
                entities.append(Entity(
                    text=brand,
                    label="BRAND",
                    start=0,
                    end=len(brand),
                    confidence=0.95
                ))
        
        for product in product_keywords:
            if product in text.lower():
                entities.append(Entity(
                    text=product,
                    label="PRODUCT",
                    start=0,
                    end=len(product),
                    confidence=0.85
                ))
        
        # Tópicos (mock)
        topics = [
            Topic(name="fashion", score=0.7, relevance="high"),
            Topic(name="lifestyle", score=0.6, relevance="medium")
        ]
        
        # Keywords (mock)
        words = text.split()
        keywords = [
            Keyword(word=word.lower(), frequency=1, tfidf_score=0.5)
            for word in words[:5] if len(word) > 3
        ]
        
        return SemanticAnalysis(
            text=text,
            entities=entities,
            topics=topics,
            keywords=keywords,
            embedding=None
        )
    
    def _calculate_trend(self, scores: List[float]) -> TrendDirection:
        """Calcula tendência de sentimento"""
        if len(scores) < 2:
            return TrendDirection(direction=TrendLabel.STABLE, change_percentage=0.0)
        
        avg_first_half = sum(scores[:len(scores)//2]) / (len(scores)//2) if len(scores) >= 2 else 0.5
        avg_second_half = sum(scores[len(scores)//2:]) / (len(scores) - len(scores)//2) if len(scores) >= 2 else 0.5
        
        diff = avg_second_half - avg_first_half
        change_pct = abs(diff * 100)
        
        if diff > 0.1:
            return TrendDirection(direction=TrendLabel.IMPROVING, change_percentage=change_pct)
        elif diff < -0.1:
            return TrendDirection(direction=TrendLabel.DECLINING, change_percentage=change_pct)
        else:
            return TrendDirection(direction=TrendLabel.STABLE, change_percentage=change_pct)


def print_analysis_result(result: InfluencerAnalysisResult):
    """Imprime resultado da análise de forma formatada"""
    print(f"\n{'='*70}")
    print(f"📊 RESULTADO DA ANÁLISE: @{result.username}")
    print(f"{'='*70}\n")
    
    print(f"👤 PERFIL:")
    print(f"   Followers: {result.followers:,}")
    print(f"   Posts analisados: {result.total_posts_analyzed}")
    print(f"   Comentários analisados: {result.total_comments_analyzed}\n")
    
    print(f"😊 SENTIMENTOS:")
    print(f"   Positivos: {result.sentiment_distribution.positive_percentage:.1f}%")
    print(f"   Negativos: {result.sentiment_distribution.negative_percentage:.1f}%")
    print(f"   Neutros: {result.sentiment_distribution.neutral_percentage:.1f}%")
    print(f"   Score Médio: {result.average_sentiment_score:.2f}")
    print(f"   Tendência: {result.sentiment_trend.direction.value.upper()}\n")
    
    print(f"🏷️  MARCAS:")
    for brand, count in result.top_brands.items():
        print(f"   • {brand}: {count} menções")
    
    print(f"\n📦 PRODUTOS:")
    for product, count in result.top_products.items():
        print(f"   • {product}: {count} menções")
    
    print(f"\n🎯 TÓPICOS PRINCIPAIS:")
    for topic in result.top_topics[:5]:
        print(f"   • {topic.name}: {topic.score:.0%} ({topic.relevance})")
    
    print(f"\n🔑 PALAVRAS-CHAVE:")
    for kw in result.top_keywords[:5]:
        print(f"   • {kw.word}: {kw.frequency} freq")
    
    print(f"\n⏱️  PROCESSAMENTO:")
    print(f"   Tempo: {result.processing_time_seconds:.2f}s")
    print(f"   Timestamp: {result.processing_timestamp}\n")


if __name__ == "__main__":
    # Exemplo de uso
    analyzer = InfluencerAnalyzer()
    
    # Analisar influenciador
    result = analyzer.analyze_influencer(
        username="natgeo",
        posts_limit=3,
        comments_per_post=15
    )
    
    if result:
        print_analysis_result(result)
