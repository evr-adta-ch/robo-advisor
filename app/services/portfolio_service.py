"""
Service de gestion des portefeuilles.
"""
from sqlalchemy.orm import Session
from typing import Optional
from app.models.models import Portfolio, PortfolioAllocation, InvestorProfile
from app.schemas.schemas import PortfolioCreate, AllocationRecommendation
from app.services.risk_service import ALLOCATION_TEMPLATES


def create_portfolio_from_recommendation(
    db: Session,
    client_id: int,
    name: str,
    recommendation: AllocationRecommendation,
    capital: float,
) -> Portfolio:
    portfolio = Portfolio(
        client_id=client_id,
        name=name,
        total_value=capital,
    )
    db.add(portfolio)
    db.flush()

    for item in recommendation.allocations:
        alloc = PortfolioAllocation(
            portfolio_id=portfolio.id,
            asset_class=item.asset_class,
            percentage=item.percentage,
            amount=item.amount,
            expected_return=item.expected_return,
            volatility=item.volatility,
        )
        db.add(alloc)

    db.commit()
    db.refresh(portfolio)
    return portfolio


def get_portfolio(db: Session, portfolio_id: int, client_id: int) -> Optional[Portfolio]:
    return (
        db.query(Portfolio)
        .filter(Portfolio.id == portfolio_id, Portfolio.client_id == client_id)
        .first()
    )


def list_portfolios(db: Session, client_id: int):
    return db.query(Portfolio).filter(Portfolio.client_id == client_id, Portfolio.is_active == True).all()


def delete_portfolio(db: Session, portfolio_id: int, client_id: int) -> bool:
    portfolio = get_portfolio(db, portfolio_id, client_id)
    if not portfolio:
        return False
    portfolio.is_active = False
    db.commit()
    return True
