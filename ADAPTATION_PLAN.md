# 🔄 Plano de Adaptação: Seu Backend Atual → Sistema Completo

**Objetivo:** Transformar seu backend FastAPI existente para incluir toda a funcionalidade proposta (webscraping, análise semântica, matching, recomendações) SEM mudar stack.

---

## 📊 O Que Você Tem Agora vs O Que Precisa

### ✅ Você JÁ TEM:
```
✅ FastAPI backend rodando
✅ PostgreSQL com 9 tabelas
✅ Análise de sentimento funcionando
✅ Análise semântica (NLP) funcionando
✅ RDF/Ontologia funcionando
✅ RAG pipeline funcionando
✅ 7 endpoints testados
```

### ❌ O Que Falta:
```
❌ Webscraping automatizado de Instagram
❌ Tabelas de Empresas e Matches
❌ Algoritmo de matching entre influencers ↔ empresas
❌ Sistema de recomendações e sugestões
❌ Histórico e trending de análises
❌ Endpoints para gerar relatórios e insights
```

---

## 🛠️ Passo a Passo: Extensão do Seu Backend

### **PASSO 1: Expandir Schema PostgreSQL**

Adicione estas novas tabelas ao seu banco:

```python
# File: backend/database/models.py - ADICIONAR AO FINAL

from sqlalchemy import Column, String, Float, Integer, JSON, ForeignKey, DateTime, Boolean, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import ARRAY
from datetime import datetime
import enum

# ============================================================
# NOVOS MODELOS PARA EMPRESAS E MATCHING
# ============================================================

class Company(Base):
    """Empresa parceira que busca influenciadores"""
    __tablename__ = "companies"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    name = Column(String, nullable=False)
    website = Column(String)
    description = Column(String)
    niches = Column(ARRAY(String))  # Ex: ['moda', 'sustentabilidade']
    
    # Critérios de busca
    ideal_follower_min = Column(Integer, default=1000)
    ideal_follower_max = Column(Integer, default=1000000)
    preferred_sentiment_min = Column(Float, default=0.6)  # Mínimo 60% positivo
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    matches = relationship("InfluencerCompanyMatch", back_populates="company")


class InfluencerCompanyMatch(Base):
    """Match entre influenciador e campanha da empresa"""
    __tablename__ = "influencer_company_matches"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    influencer_id = Column(String, ForeignKey("influencer_analysis.influencer_id"))
    company_id = Column(String, ForeignKey("companies.id"))
    
    # Scores
    semantic_match_score = Column(Float)  # 0-1: similaridade em tópicos
    sentiment_score = Column(Float)  # 0-1: qualidade de sentimento
    engagement_score = Column(Float)  # 0-1: nível de engajamento
    overall_match_score = Column(Float)  # média ponderada
    
    # Status
    status = Column(String, default="suggested")  # suggested, approved, rejected, active
    match_reason = Column(String)  # Descrição do match
    suggested_improvements = Column(ARRAY(String))  # Sugestões de melhorias
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    influencer = relationship("InfluencerAnalysis", backref="matches")
    company = relationship("Company", back_populates="matches")


class AnalysisHistory(Base):
    """Histórico de análises para rastrear evolução"""
    __tablename__ = "analysis_history"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    analysis_id = Column(String, ForeignKey("influencer_analysis.id"))
    
    # Métrica rastreada
    metric_name = Column(String)  # 'sentiment_score', 'topic_distribution', etc
    metric_value = Column(JSON)  # Valor da métrica
    
    # Timestamp
    recorded_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    analysis = relationship("InfluencerAnalysis", backref="history")


class RecommendationFeedback(Base):
    """Feedback dos usuários sobre recomendações"""
    __tablename__ = "recommendation_feedback"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid4()))
    match_id = Column(String, ForeignKey("influencer_company_matches.id"))
    
    # Feedback
    feedback_type = Column(String)  # 'match_useful', 'suggestion_helpful', 'issue'
    rating = Column(Integer)  # 1-5 stars
    comment = Column(String)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    match = relationship("InfluencerCompanyMatch", backref="feedbacks")
```

---

### **PASSO 2: Criar Serviço de Webscraping**

```python
# File: src/instagram_scraper.py

import instagrapi
from datetime import datetime, timedelta
import logging
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)

class InstagramScraperService:
    """Serviço para coletar dados do Instagram (com fallback)"""
    
    def __init__(self, username: Optional[str] = None, password: Optional[str] = None):
        """
        Args:
            username: Username Instagram (optional)
            password: Password Instagram (optional)
        """
        self.client = None
        if username and password:
            try:
                self.client = instagrapi.Client()
                self.client.login(username, password)
                logger.info("✅ Conectado ao Instagram com credenciais reais")
            except Exception as e:
                logger.warning(f"⚠️ Falha ao conectar Instagram real: {e}. Usando modo fallback.")
                self.client = None
    
    def scrape_influencer(self, username: str) -> Dict:
        """
        Coleta dados de um influenciador
        
        Returns:
            {
                'profile': {...},
                'posts': [
                    {
                        'id': str,
                        'caption': str,
                        'likes': int,
                        'comments_count': int,
                        'views': int,
                        'posted_at': datetime,
                        'comments': [...]
                    }
                ]
            }
        """
        
        if self.client:
            return self._scrape_real(username)
        else:
            return self._scrape_simulated(username)
    
    def _scrape_real(self, username: str) -> Dict:
        """Coleta real do Instagram"""
        try:
            user = self.client.user_info_by_username(username)
            user_id = user.pk
            
            profile = {
                'username': user.username,
                'full_name': user.full_name,
                'bio': user.biography,
                'follower_count': user.follower_count,
                'following_count': user.following_count,
                'posts_count': user.media_count,
                'profile_pic_url': user.profile_pic_url,
                'verified': user.is_verified,
            }
            
            # Buscar últimos posts
            posts = []
            medias = self.client.user_medias(user_id, amount=10)
            
            for media in medias:
                post_data = {
                    'id': str(media.pk),
                    'caption': media.caption or "",
                    'likes': media.like_count,
                    'comments_count': media.comment_count,
                    'views': media.view_count or 0,
                    'posted_at': media.taken_at,
                    'comments': []
                }
                
                # Buscar comentários
                try:
                    comments = self.client.media_comments(media.pk, amount=30)
                    for comment in comments:
                        post_data['comments'].append({
                            'id': str(comment.pk),
                            'text': comment.text,
                            'author': comment.user.username,
                            'likes': comment.like_count,
                            'created_at': comment.created_at,
                        })
                except:
                    logger.warning(f"Erro ao buscar comentários para post {media.pk}")
                
                posts.append(post_data)
            
            return {
                'profile': profile,
                'posts': posts,
                'mode': 'real'
            }
        
        except Exception as e:
            logger.error(f"Erro no scraping real: {e}. Fallback para simulado.")
            return self._scrape_simulated(username)
    
    def _scrape_simulated(self, username: str) -> Dict:
        """Fallback: dados simulados (quando API não disponível)"""
        
        niches_data = {
            'natgeo': {
                'niche': 'travel',
                'bio': 'National Geographic - Compartilhando o melhor do mundo',
                'followers': 150000,
            },
            'fashionista': {
                'niche': 'fashion',
                'bio': 'Fashion & Lifestyle Content Creator',
                'followers': 85000,
            },
            'techblogger': {
                'niche': 'tech',
                'bio': 'Resenhas de tecnologia e gadgets',
                'followers': 45000,
            },
        }
        
        user_data = niches_data.get(username.lower(), {
            'niche': 'lifestyle',
            'bio': f'Conteúdo em {username}',
            'followers': 50000,
        })
        
        profile = {
            'username': username,
            'full_name': username.title(),
            'bio': user_data['bio'],
            'follower_count': user_data['followers'],
            'following_count': 2000,
            'posts_count': 250,
            'profile_pic_url': 'https://via.placeholder.com/150',
            'verified': user_data['followers'] > 100000,
        }
        
        # Gerar posts simulados
        posts = []
        for i in range(3):
            comments_list = [
                {'id': f'c{i}_{j}', 'text': text, 'author': f'user_{j}', 'likes': 15, 'created_at': datetime.utcnow()}
                for j, text in enumerate([
                    'Que legal! Adorei o conteúdo',
                    'Incrível! Muito bom mesmo',
                    'Excelente postagem, parabéns!',
                    'Sensacional, continuem assim!',
                ])
            ]
            
            posts.append({
                'id': f'post_{i}',
                'caption': f'Post incrível #{i+1} sobre {user_data["niche"]}',
                'likes': 1200 + (i * 300),
                'comments_count': len(comments_list),
                'views': 5000 + (i * 1000),
                'posted_at': datetime.utcnow() - timedelta(days=i),
                'comments': comments_list,
            })
        
        return {
            'profile': profile,
            'posts': posts,
            'mode': 'simulated'
        }


# Função helper
def get_scraper() -> InstagramScraperService:
    """Factory para instanciar scraper"""
    return InstagramScraperService(
        username=os.getenv("INSTAGRAM_USERNAME"),
        password=os.getenv("INSTAGRAM_PASSWORD")
    )
```

**Instalação:**
```bash
pip install instagrapi
```

---

### **PASSO 3: Criar Serviço de Matching**

```python
# File: backend/services/matching_service.py

from typing import List, Dict
from sqlalchemy.orm import Session
from backend.database.models import (
    InfluencerAnalysis, Company, InfluencerCompanyMatch
)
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
        if not company_niches:
            return 0.0
        
        # Contar interseção
        intersection = sum(
            1 for topic in influencer_topics
            if any(
                niche.lower() in topic.lower() or topic.lower() in niche.lower()
                for niche in company_niches
            )
        )
        
        return min(intersection / len(company_niches), 1.0)
    
    @staticmethod
    def calculate_engagement_score(avg_engagement_rate: float) -> float:
        """Normalize engagement rate to 0-1 score"""
        # Engajamento típico é 2-5%, excelente é 10%+
        return min(avg_engagement_rate / 0.05, 1.0)
    
    @staticmethod
    def calculate_match_score(
        semantic_score: float,
        sentiment_score: float,
        engagement_score: float,
        weights: Dict[str, float] = None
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
        
        topics = ", ".join(influencer.main_topics[:3]) if influencer.main_topics else "diversos"
        
        return (
            f"Influenciador @{influencer.username} alinhado com {company.name} "
            f"em tópicos: {topics}. "
            f"Score semântico: {scores['semantic']*100:.0f}%, "
            f"Sentimento: {scores['sentiment']*100:.0f}%"
        )
    
    @staticmethod
    def generate_suggestions(
        influencer: InfluencerAnalysis,
        company: Company
    ) -> List[str]:
        """Gera sugestões personalizadas de melhorias"""
        suggestions = []
        
        # Analisar sentimento
        if hasattr(influencer, 'positive_percentage'):
            if influencer.positive_percentage < 70:
                suggestions.append(
                    "📈 Aumentar conteúdo positivo e mais engajante com audiência"
                )
            
            if getattr(influencer, 'negative_percentage', 0) > 30:
                suggestions.append(
                    "⚠️ Reduzir conteúdo controverso ou negativo"
                )
        
        # Analisar tópicos
        company_niches = company.niches or []
        influencer_topics = getattr(influencer, 'main_topics', []) or []
        
        missing_niches = set(company_niches) - set(influencer_topics)
        for niche in missing_niches:
            suggestions.append(
                f"🏷️ Incorporar mais conteúdo sobre '{niche}' para alinhar com {company.name}"
            )
        
        # Analisar engajamento
        if hasattr(influencer, 'avg_engagement_rate'):
            if influencer.avg_engagement_rate < 0.02:  # < 2%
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
        
        # Buscar influenciadores no nicho (ou próximos)
        analyses = db.query(InfluencerAnalysis).all()
        
        for analysis in analyses:
            # Skip se não tem dados suficientes
            if not analysis.main_topics or analysis.positive_percentage is None:
                continue
            
            # Calcular scores
            semantic_score = MatchingService.calculate_semantic_similarity(
                analysis.main_topics,
                company.niches or []
            )
            
            sentiment_score = analysis.positive_percentage / 100.0
            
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
                    'influencer': analysis,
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
        
        # Ordenar por score overall
        matches.sort(key=lambda x: x['scores']['overall'], reverse=True)
        
        return matches
    
    @staticmethod
    def save_matches(
        db: Session,
        company: Company,
        matches: List[Dict]
    ) -> None:
        """Salva matches no banco de dados"""
        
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
        
        db.commit()
        logger.info(f"✅ {len(matches)} matches salvos para empresa {company.name}")
```

---

### **PASSO 4: Criar Novos Endpoints**

```python
# File: backend/routes/companies.py - NOVO ARQUIVO

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.database.database import get_db
from backend.database.models import Company, InfluencerCompanyMatch
from backend.services.matching_service import MatchingService
from pydantic import BaseModel
from typing import List, Optional
from uuid import uuid4
from datetime import datetime

router = APIRouter(prefix="/api/v1/companies", tags=["companies"])

# ============================================================
# SCHEMAS
# ============================================================

class CompanyCreate(BaseModel):
    name: str
    website: Optional[str] = None
    description: Optional[str] = None
    niches: List[str]
    ideal_follower_min: Optional[int] = 1000
    ideal_follower_max: Optional[int] = 1000000
    preferred_sentiment_min: Optional[float] = 0.6

class CompanyResponse(BaseModel):
    id: str
    name: str
    website: Optional[str]
    description: Optional[str]
    niches: List[str]
    ideal_follower_min: int
    ideal_follower_max: int
    preferred_sentiment_min: float
    created_at: datetime

    class Config:
        from_attributes = True

class MatchResponse(BaseModel):
    id: str
    influencer_id: str
    company_id: str
    semantic_match_score: float
    sentiment_score: float
    engagement_score: float
    overall_match_score: float
    status: str
    match_reason: str
    suggested_improvements: List[str]
    created_at: datetime

    class Config:
        from_attributes = True

# ============================================================
# ENDPOINTS
# ============================================================

@router.post("/", response_model=CompanyResponse)
def create_company(
    company: CompanyCreate,
    db: Session = Depends(get_db)
):
    """Criar uma nova empresa"""
    
    new_company = Company(
        id=str(uuid4()),
        name=company.name,
        website=company.website,
        description=company.description,
        niches=company.niches,
        ideal_follower_min=company.ideal_follower_min,
        ideal_follower_max=company.ideal_follower_max,
        preferred_sentiment_min=company.preferred_sentiment_min,
    )
    
    db.add(new_company)
    db.commit()
    db.refresh(new_company)
    
    return new_company

@router.get("/", response_model=List[CompanyResponse])
def list_companies(db: Session = Depends(get_db)):
    """Listar todas as empresas"""
    companies = db.query(Company).all()
    return companies

@router.get("/{company_id}", response_model=CompanyResponse)
def get_company(company_id: str, db: Session = Depends(get_db)):
    """Buscar empresa por ID"""
    company = db.query(Company).filter(Company.id == company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Empresa não encontrada")
    return company

@router.post("/{company_id}/find-matches", response_model=List[MatchResponse])
def find_matches(
    company_id: str,
    min_score: float = 0.6,
    db: Session = Depends(get_db)
):
    """
    Encontrar influenciadores compatíveis com a empresa
    
    - **company_id**: ID da empresa
    - **min_score**: Score mínimo para recomendação (0-1)
    """
    
    # Buscar empresa
    company = db.query(Company).filter(Company.id == company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Empresa não encontrada")
    
    # Encontrar matches
    matches_list = MatchingService.find_matches_for_company(db, company, min_score)
    
    # Salvar matches
    MatchingService.save_matches(db, company, matches_list)
    
    # Retornar matches salvos
    saved_matches = db.query(InfluencerCompanyMatch).filter(
        InfluencerCompanyMatch.company_id == company_id
    ).all()
    
    return [match for match in saved_matches if match.overall_match_score >= min_score]

@router.get("/{company_id}/matches", response_model=List[MatchResponse])
def get_company_matches(
    company_id: str,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Listar matches de uma empresa"""
    
    query = db.query(InfluencerCompanyMatch).filter(
        InfluencerCompanyMatch.company_id == company_id
    )
    
    if status:
        query = query.filter(InfluencerCompanyMatch.status == status)
    
    matches = query.order_by(InfluencerCompanyMatch.overall_match_score.desc()).all()
    
    return matches

@router.put("/{company_id}/matches/{match_id}/approve")
def approve_match(
    company_id: str,
    match_id: str,
    db: Session = Depends(get_db)
):
    """Aprovar um match"""
    
    match = db.query(InfluencerCompanyMatch).filter(
        InfluencerCompanyMatch.id == match_id,
        InfluencerCompanyMatch.company_id == company_id
    ).first()
    
    if not match:
        raise HTTPException(status_code=404, detail="Match não encontrado")
    
    match.status = "approved"
    match.updated_at = datetime.utcnow()
    db.commit()
    
    return {"message": "Match aprovado", "status": "approved"}

@router.put("/{company_id}/matches/{match_id}/reject")
def reject_match(
    company_id: str,
    match_id: str,
    db: Session = Depends(get_db)
):
    """Rejeitar um match"""
    
    match = db.query(InfluencerCompanyMatch).filter(
        InfluencerCompanyMatch.id == match_id,
        InfluencerCompanyMatch.company_id == company_id
    ).first()
    
    if not match:
        raise HTTPException(status_code=404, detail="Match não encontrado")
    
    match.status = "rejected"
    match.updated_at = datetime.utcnow()
    db.commit()
    
    return {"message": "Match rejeitado", "status": "rejected"}
```

---

### **PASSO 5: Criar Endpoint de Webscraping**

```python
# File: backend/routes/scraping.py - NOVO ARQUIVO

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from backend.database.database import get_db
from backend.database.models import InfluencerAnalysis, Post, Comment
from backend.services.analysis_service import AnalysisService
from src.instagram_scraper import get_scraper
from pydantic import BaseModel
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/scraping", tags=["scraping"])

# ============================================================
# SCHEMAS
# ============================================================

class ScrapeRequest(BaseModel):
    username: str
    analyze: bool = True  # Já fazer análise após scrape

class ScrapeResponse(BaseModel):
    username: str
    status: str
    posts_scraped: int
    comments_scraped: int
    message: str

# ============================================================
# ENDPOINTS
# ============================================================

@router.post("/scrape", response_model=ScrapeResponse)
async def scrape_influencer(
    request: ScrapeRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Scrape de um influenciador do Instagram
    
    - **username**: Username do Instagram
    - **analyze**: Se True, já executa análise de sentimento + semântica
    """
    
    try:
        # Scrape
        scraper = get_scraper()
        data = scraper.scrape_influencer(request.username)
        
        # Verificar se influenciador já existe
        influencer = db.query(InfluencerAnalysis).filter(
            InfluencerAnalysis.username == request.username
        ).first()
        
        if not influencer:
            # Criar novo
            influencer = InfluencerAnalysis(
                username=request.username,
                follower_count=data['profile']['follower_count'],
                niche="general"
            )
            db.add(influencer)
            db.flush()
        
        # Salvar posts e comentários
        posts_count = 0
        comments_count = 0
        
        for post_data in data['posts']:
            post = Post(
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
                    post_id=post.id,
                    comment_text=comment_data['text'],
                    author=comment_data.get('author', 'unknown'),
                    likes=comment_data.get('likes', 0),
                )
                db.add(comment)
                comments_count += 1
        
        db.commit()
        
        # Se analyze=True, agendar análise em background
        if request.analyze:
            background_tasks.add_task(
                AnalysisService.analyze_influencer_async,
                influencer.id,
                db
            )
        
        return ScrapeResponse(
            username=request.username,
            status="success",
            posts_scraped=posts_count,
            comments_scraped=comments_count,
            message=f"✅ Scrape concluído. Modo: {data['mode']}"
        )
    
    except Exception as e:
        logger.error(f"Erro no scraping: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Erro ao fazer scraping: {str(e)}")

@router.post("/scrape-batch")
async def scrape_batch(
    usernames: List[str],
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Scrape de múltiplos influenciadores
    
    - **usernames**: Lista de usernames para scraping
    """
    
    results = []
    
    for username in usernames:
        background_tasks.add_task(
            scrape_influencer,
            ScrapeRequest(username=username, analyze=True),
            None,
            db
        )
        results.append({"username": username, "status": "queued"})
    
    return {
        "message": f"{len(usernames)} scrapes agendados",
        "results": results
    }
```

---

### **PASSO 6: Integrar Novos Endpoints ao Main**

```python
# File: backend/main.py - MODIFICAR

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routes import analysis, companies, scraping  # ← ADICIONAR

app = FastAPI(title="Sentrix Backend")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rotas EXISTENTES
app.include_router(analysis.router)

# NOVAS ROTAS
app.include_router(companies.router)  # ← ADICIONAR
app.include_router(scraping.router)   # ← ADICIONAR

@app.get("/api/v1/health")
def health_check():
    return {"status": "ok"}
```

---

## 🗂️ Estrutura Final do Projeto

```
sentrix/
├── src/
│   ├── instagram_scraper.py          ← NOVO: Webscraping
│   ├── influencer_analyzer.py        ✅ Existente
│   ├── semantic_web.py               ✅ Existente
│   └── rag_pipeline.py               ✅ Existente
│
├── backend/
│   ├── main.py                       ✏️ Modificado
│   ├── database/
│   │   ├── models.py                 ✏️ Modificado (novas tabelas)
│   │   └── database.py               ✅ Existente
│   ├── routes/
│   │   ├── analysis.py               ✅ Existente
│   │   ├── companies.py              ← NOVO
│   │   └── scraping.py               ← NOVO
│   ├── services/
│   │   ├── analysis_service.py       ✅ Existente
│   │   └── matching_service.py       ← NOVO
│   └── config.py                     ✅ Existente
│
├── venv/                             ✅ Existente
└── ADAPTATION_PLAN.md                ← Este arquivo
```

---

## 📋 Checklist de Implementação

- [ ] **Passo 1:** Adicionar novos modelos ao `models.py`
- [ ] **Passo 2:** Criar `src/instagram_scraper.py`
- [ ] **Passo 3:** Criar `backend/services/matching_service.py`
- [ ] **Passo 4:** Criar `backend/routes/companies.py`
- [ ] **Passo 5:** Criar `backend/routes/scraping.py`
- [ ] **Passo 6:** Modificar `backend/main.py`
- [ ] **Migração BD:** Rodar alembic para criar tabelas
- [ ] **Testes:** Testar cada novo endpoint

---

## 🧪 Testes dos Novos Endpoints

```bash
# 1. Criar empresa
curl -X POST http://localhost:8000/api/v1/companies \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Nike",
    "website": "nike.com",
    "description": "Multinacional de esportes",
    "niches": ["esportes", "fitness", "lifestyle"]
  }'

# 2. Scrape de influenciador
curl -X POST http://localhost:8000/api/v1/scraping/scrape \
  -H "Content-Type: application/json" \
  -d '{
    "username": "natgeo",
    "analyze": true
  }'

# 3. Encontrar matches
curl -X POST http://localhost:8000/api/v1/companies/{company_id}/find-matches \
  -H "Content-Type: application/json"

# 4. Listar matches
curl -X GET http://localhost:8000/api/v1/companies/{company_id}/matches

# 5. Aprovar match
curl -X PUT http://localhost:8000/api/v1/companies/{company_id}/matches/{match_id}/approve
```

---

## 🎯 Próximas Fases

### **Fase 2: Automação de Scraping**
- [ ] Adicionar scheduler (APScheduler) para scraping automático
- [ ] Webhook para triggerar scraping sob demanda

### **Fase 3: Relatórios**
- [ ] Endpoint para exportar relatórios em PDF
- [ ] Dashboard de insights (necessita frontend)

### **Fase 4: Feedback & ML**
- [ ] Incorporar feedback do usuário para refinar matches
- [ ] Fine-tuning de modelos com dados históricos

---

## ⚠️ Notas Importantes

### Performance
- Scraping em modo simulado é instantâneo
- Análise ainda é rápida (0.007s)
- Matches podem levar alguns segundos em 1000+ influenciadores

### Limitações do Approach Atual
- ⚠️ instagrapi pode ter issues com captcha do Instagram
- ⚠️ Scraping real depende de credenciais válidas
- ⚠️ Taxa de requisições limitada pelo Instagram

### Alternativas Futuras
- Usar **N8N** como layer separado para scraping (não afronta limites)
- Migrar dados para **Supabase** (melhor escalabilidade)
- Usar **Flutterflow** para frontend rápido

---

## 💾 Instalação Rápida

```bash
# Dentro da venv
pip install instagrapi  # Para scraping real
pip install APScheduler  # Para agendamento (fase 2)

# Atualizar banco
alembic upgrade head
```

---

**Pronto para começar? Qual passo você quer implementar primeiro?**

