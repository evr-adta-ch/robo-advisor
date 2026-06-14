from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.v1.deps import get_current_client
from app.schemas.schemas import (
    RiskQuestionnaireInput,
    InvestorProfileResponse,
    AllocationRecommendation,
)
from app.models.models import Client, InvestorProfile
from app.services.risk_service import (
    compute_risk_score,
    score_to_profile,
    build_allocation_recommendation,
)

router = APIRouter(prefix="/profiles", tags=["Profil Investisseur"])


@router.post(
    "/",
    response_model=InvestorProfileResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Créer ou mettre à jour le profil de risque",
)
def create_or_update_profile(
    data: RiskQuestionnaireInput,
    db: Session = Depends(get_db),
    current_client: Client = Depends(get_current_client),
):
    """
    Soumet le questionnaire de risque. Calcule le score (0-100), détermine le
    profil (conservateur → agressif) et persiste le résultat.
    """
    score = compute_risk_score(data)
    profile_type = score_to_profile(score)

    existing = current_client.profile
    if existing:
        existing.risk_profile = profile_type
        existing.investment_horizon_years = data.investment_horizon_years
        existing.monthly_income = data.monthly_income
        existing.monthly_savings = data.monthly_savings
        existing.initial_capital = data.initial_capital
        existing.investment_goals = data.investment_goals
        existing.score = score
        db.commit()
        db.refresh(existing)
        return existing

    profile = InvestorProfile(
        client_id=current_client.id,
        risk_profile=profile_type,
        investment_horizon_years=data.investment_horizon_years,
        monthly_income=data.monthly_income,
        monthly_savings=data.monthly_savings,
        initial_capital=data.initial_capital,
        investment_goals=data.investment_goals,
        score=score,
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


@router.get(
    "/",
    response_model=InvestorProfileResponse,
    summary="Lire son profil de risque",
)
def get_profile(current_client: Client = Depends(get_current_client)):
    if not current_client.profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aucun profil trouvé. Veuillez compléter le questionnaire.",
        )
    return current_client.profile


@router.get(
    "/recommendation",
    response_model=AllocationRecommendation,
    summary="Obtenir la recommandation d'allocation",
)
def get_recommendation(current_client: Client = Depends(get_current_client)):
    """
    Retourne l'allocation recommandée selon le profil de risque enregistré,
    avec le détail par classe d'actifs (%, montant, rendement attendu, volatilité).
    """
    profile = current_client.profile
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Complétez d'abord le questionnaire de risque.",
        )
    return build_allocation_recommendation(
        profile.risk_profile,
        profile.score,
        profile.initial_capital,
    )
