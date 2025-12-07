"""
Routes: Companies
Endpoints para gerenciar empresas e matches
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from backend.database.database import get_db_session
from backend.database.models import Company, InfluencerCompanyMatch, Influencer
from backend.services.matching_service import MatchingService
from pydantic import BaseModel
from typing import List, Optional
from uuid import uuid4
from datetime import datetime
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/companies", tags=["companies"])

# ============================================================
# SCHEMAS
# ============================================================

class CompanyCreate(BaseModel):
    """Schema para criar empresa"""
    name: str
    website: Optional[str] = None
    description: Optional[str] = None
    niches: List[str]
    ideal_follower_min: Optional[int] = 1000
    ideal_follower_max: Optional[int] = 1000000
    preferred_sentiment_min: Optional[float] = 0.6

class CompanyResponse(BaseModel):
    """Schema de resposta de empresa"""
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


class MatchScores(BaseModel):
    """Scores de um match"""
    semantic: float
    sentiment: float
    engagement: float
    overall: float


class MatchResponse(BaseModel):
    """Schema de resposta de match"""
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

@router.post("/", response_model=CompanyResponse, status_code=201)
def create_company(
    company: CompanyCreate,
    db: Session = Depends(get_db_session)
):
    """
    Criar uma nova empresa
    
    - **name**: Nome da empresa
    - **website**: Site da empresa
    - **description**: Descrição
    - **niches**: Lista de nichos (ex: ['moda', 'sustentabilidade'])
    - **ideal_follower_min**: Mínimo de seguidores desejado
    - **ideal_follower_max**: Máximo de seguidores desejado
    - **preferred_sentiment_min**: Sentimento positivo mínimo (0-1)
    """
    
    # Verificar se já existe
    existing = db.query(Company).filter(Company.name == company.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Empresa já existe")
    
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
    
    logger.info(f"✅ Empresa criada: {new_company.name}")
    
    return new_company


@router.get("/", response_model=List[CompanyResponse])
def list_companies(db: Session = Depends(get_db_session)):
    """Listar todas as empresas"""
    companies = db.query(Company).order_by(Company.created_at.desc()).all()
    return companies


@router.get("/{company_id}", response_model=CompanyResponse)
def get_company(company_id: str, db: Session = Depends(get_db_session)):
    """Buscar empresa por ID"""
    company = db.query(Company).filter(Company.id == company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Empresa não encontrada")
    return company


@router.post("/{company_id}/find-matches", response_model=dict)
def find_matches(
    company_id: str,
    min_score: float = 0.6,
    db: Session = Depends(get_db_session)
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
    
    logger.info(f"🔍 Buscando matches para {company.name} (min_score: {min_score})")
    
    # Encontrar matches
    matches_list = MatchingService.find_matches_for_company(db, company, min_score)
    
    if not matches_list:
        logger.warning(f"⚠️ Nenhum match encontrado para {company.name}")
        return {
            "company": company.name,
            "matches_found": 0,
            "matches": [],
            "message": "Nenhum influenciador encontrado com o score mínimo"
        }
    
    # Salvar matches
    saved_matches = MatchingService.save_matches(db, company, matches_list)
    
    return {
        "company": company.name,
        "matches_found": len(saved_matches),
        "matches": [
            {
                "influencer_username": match.influencer.username,
                "influencer_followers": match.influencer.followers,
                "overall_score": round(match.overall_match_score, 2),
                "semantic_score": round(match.semantic_match_score, 2),
                "sentiment_score": round(match.sentiment_score, 2),
                "engagement_score": round(match.engagement_score, 2),
                "status": match.status,
                "match_reason": match.match_reason,
                "suggestions": match.suggested_improvements,
            }
            for match in saved_matches
        ],
        "message": f"✅ {len(saved_matches)} matches encontrados"
    }


@router.get("/{company_id}/matches", response_model=List[MatchResponse])
def get_company_matches(
    company_id: str,
    status: Optional[str] = None,
    db: Session = Depends(get_db_session)
):
    """
    Listar matches de uma empresa
    
    - **company_id**: ID da empresa
    - **status**: Filtrar por status (suggested, approved, rejected, active)
    """
    
    # Verificar se empresa existe
    company = db.query(Company).filter(Company.id == company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Empresa não encontrada")
    
    query = db.query(InfluencerCompanyMatch).filter(
        InfluencerCompanyMatch.company_id == company_id
    )
    
    if status:
        query = query.filter(InfluencerCompanyMatch.status == status)
    
    matches = query.order_by(InfluencerCompanyMatch.overall_match_score.desc()).all()
    
    return matches


@router.put("/{company_id}/matches/{match_id}/approve", response_model=dict)
def approve_match(
    company_id: str,
    match_id: str,
    db: Session = Depends(get_db_session)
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
    
    logger.info(f"✅ Match aprovado: {match.influencer_id}")
    
    return {
        "message": "Match aprovado",
        "status": "approved",
        "match_id": match.id
    }


@router.put("/{company_id}/matches/{match_id}/reject", response_model=dict)
def reject_match(
    company_id: str,
    match_id: str,
    db: Session = Depends(get_db_session)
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
    
    logger.info(f"❌ Match rejeitado: {match.influencer_id}")
    
    return {
        "message": "Match rejeitado",
        "status": "rejected",
        "match_id": match.id
    }


@router.get("/{company_id}/matches/{match_id}", response_model=MatchResponse)
def get_match_details(
    company_id: str,
    match_id: str,
    db: Session = Depends(get_db_session)
):
    """Obter detalhes completos de um match"""
    
    match = db.query(InfluencerCompanyMatch).filter(
        InfluencerCompanyMatch.id == match_id,
        InfluencerCompanyMatch.company_id == company_id
    ).first()
    
    if not match:
        raise HTTPException(status_code=404, detail="Match não encontrado")
    
    return match


@router.delete("/{company_id}", response_model=dict, status_code=200)
def delete_company(
    company_id: str,
    db: Session = Depends(get_db_session)
):
    """Deletar uma empresa e todos seus matches"""
    
    company = db.query(Company).filter(Company.id == company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Empresa não encontrada")
    
    name = company.name
    db.delete(company)
    db.commit()
    
    logger.info(f"🗑️  Empresa deletada: {name}")
    
    return {
        "message": f"Empresa {name} deletada com sucesso",
        "company_id": company_id
    }
