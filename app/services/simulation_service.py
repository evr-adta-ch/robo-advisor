"""
Service de simulation de performance (Monte-Carlo simplifié : 3 scénarios).
"""
import math
from sqlalchemy.orm import Session
from app.models.models import Portfolio, PerformanceSimulation, PortfolioAllocation
from app.schemas.schemas import SimulationRequest, SimulationResponse


def _compound_growth(
    initial: float,
    monthly_contrib: float,
    annual_rate: float,
    years: int,
) -> float:
    """Future value with monthly contributions using compound interest."""
    r = annual_rate / 100 / 12
    n = years * 12
    if r == 0:
        return initial + monthly_contrib * n
    fv_lump = initial * (1 + r) ** n
    fv_annuity = monthly_contrib * (((1 + r) ** n - 1) / r)
    return fv_lump + fv_annuity


def _portfolio_expected_return(portfolio: Portfolio) -> float:
    """Weighted average expected return across allocations."""
    total_pct = sum(a.percentage for a in portfolio.allocations)
    if total_pct == 0:
        return 5.0
    return sum(a.expected_return * a.percentage / total_pct for a in portfolio.allocations)


def run_simulation(
    db: Session,
    portfolio: Portfolio,
    req: SimulationRequest,
) -> PerformanceSimulation:
    initial = req.initial_value if req.initial_value is not None else portfolio.total_value
    base_rate = _portfolio_expected_return(portfolio)

    pessimistic_rate = max(base_rate - 4, 0)
    realistic_rate = base_rate
    optimistic_rate = base_rate + 4

    pess = _compound_growth(initial, req.monthly_contribution, pessimistic_rate, req.horizon_years)
    real = _compound_growth(initial, req.monthly_contribution, realistic_rate, req.horizon_years)
    opti = _compound_growth(initial, req.monthly_contribution, optimistic_rate, req.horizon_years)

    sim = PerformanceSimulation(
        portfolio_id=portfolio.id,
        horizon_years=req.horizon_years,
        initial_value=initial,
        monthly_contribution=req.monthly_contribution,
        pessimistic_value=round(pess, 2),
        realistic_value=round(real, 2),
        optimistic_value=round(opti, 2),
        annual_return_rate=round(realistic_rate, 2),
    )
    db.add(sim)
    db.commit()
    db.refresh(sim)
    return sim


def list_simulations(db: Session, portfolio_id: int):
    return (
        db.query(PerformanceSimulation)
        .filter(PerformanceSimulation.portfolio_id == portfolio_id)
        .order_by(PerformanceSimulation.created_at.desc())
        .all()
    )
