from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.api.v1.deps import get_current_client
from app.schemas.schemas import SimulationRequest, SimulationResponse
from app.models.models import Client
from app.services.portfolio_service import get_portfolio
from app.services.simulation_service import run_simulation, list_simulations

router = APIRouter(prefix="/portfolios", tags=["Simulations de rendement"])


@router.post(
    "/{portfolio_id}/simulations",
    response_model=SimulationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Simuler la performance d'un portefeuille",
)
def simulate(
    portfolio_id: int,
    req: SimulationRequest,
    db: Session = Depends(get_db),
    current_client: Client = Depends(get_current_client),
):
    """
    Lance une simulation sur 3 scénarios (pessimiste / réaliste / optimiste)
    en utilisant les paramètres de rendement et de volatilité du portefeuille.
    """
    portfolio = get_portfolio(db, portfolio_id, current_client.id)
    if not portfolio:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Portefeuille introuvable.")
    return run_simulation(db, portfolio, req)


@router.get(
    "/{portfolio_id}/simulations",
    response_model=List[SimulationResponse],
    summary="Historique des simulations d'un portefeuille",
)
def get_simulations(
    portfolio_id: int,
    db: Session = Depends(get_db),
    current_client: Client = Depends(get_current_client),
):
    portfolio = get_portfolio(db, portfolio_id, current_client.id)
    if not portfolio:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Portefeuille introuvable.")
    return list_simulations(db, portfolio_id)
