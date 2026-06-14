from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.api.v1.deps import get_current_client
from app.schemas.schemas import PortfolioCreate, PortfolioResponse, MessageResponse
from app.models.models import Client
from app.services.portfolio_service import (
    create_portfolio_from_recommendation,
    get_portfolio,
    list_portfolios,
    delete_portfolio,
)
from app.services.risk_service import build_allocation_recommendation

router = APIRouter(prefix="/portfolios", tags=["Portefeuilles"])


@router.post(
    "/",
    response_model=PortfolioResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Créer un portefeuille selon la recommandation",
)
def create_portfolio(
    data: PortfolioCreate,
    db: Session = Depends(get_db),
    current_client: Client = Depends(get_current_client),
):
    """
    Crée un portefeuille en appliquant l'allocation recommandée au capital
    initial du profil de risque du client.
    """
    profile = current_client.profile
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Complétez d'abord le questionnaire de risque.",
        )
    recommendation = build_allocation_recommendation(
        profile.risk_profile, profile.score, profile.initial_capital
    )
    portfolio = create_portfolio_from_recommendation(
        db, current_client.id, data.name, recommendation, profile.initial_capital
    )
    return portfolio


@router.get(
    "/",
    response_model=List[PortfolioResponse],
    summary="Lister tous ses portefeuilles",
)
def list_my_portfolios(
    db: Session = Depends(get_db),
    current_client: Client = Depends(get_current_client),
):
    return list_portfolios(db, current_client.id)


@router.get(
    "/{portfolio_id}",
    response_model=PortfolioResponse,
    summary="Détail d'un portefeuille",
)
def get_my_portfolio(
    portfolio_id: int,
    db: Session = Depends(get_db),
    current_client: Client = Depends(get_current_client),
):
    portfolio = get_portfolio(db, portfolio_id, current_client.id)
    if not portfolio:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Portefeuille introuvable.")
    return portfolio


@router.delete(
    "/{portfolio_id}",
    response_model=MessageResponse,
    summary="Archiver un portefeuille",
)
def archive_portfolio(
    portfolio_id: int,
    db: Session = Depends(get_db),
    current_client: Client = Depends(get_current_client),
):
    if not delete_portfolio(db, portfolio_id, current_client.id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Portefeuille introuvable.")
    return MessageResponse(message="Portefeuille archivé avec succès.")
