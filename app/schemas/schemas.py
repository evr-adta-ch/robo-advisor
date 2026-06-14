from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List
from datetime import datetime
from app.models.models import RiskProfile, AssetClass


# ── Token ─────────────────────────────────────────────────────────────────────

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    client_id: Optional[int] = None


# ── Client ────────────────────────────────────────────────────────────────────

class ClientCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    age: int = Field(..., ge=18, le=100)


class ClientUpdate(BaseModel):
    first_name: Optional[str] = Field(None, max_length=100)
    last_name: Optional[str] = Field(None, max_length=100)
    age: Optional[int] = Field(None, ge=18, le=100)


class ClientResponse(BaseModel):
    id: int
    email: str
    first_name: str
    last_name: str
    age: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ── Investor Profile ──────────────────────────────────────────────────────────

class RiskQuestionnaireInput(BaseModel):
    """Questionnaire to compute risk score and profile."""
    investment_horizon_years: int = Field(..., ge=1, le=30, description="Horizon d'investissement en années")
    monthly_income: float = Field(..., gt=0, description="Revenu mensuel net (€)")
    monthly_savings: float = Field(..., ge=0, description="Épargne mensuelle (€)")
    initial_capital: float = Field(..., ge=0, description="Capital initial à investir (€)")
    investment_goals: Optional[str] = Field(None, description="Objectifs d'investissement")
    # Risk tolerance questions (1=very low … 5=very high)
    loss_tolerance: int = Field(..., ge=1, le=5, description="Tolérance aux pertes (1=faible, 5=élevée)")
    financial_knowledge: int = Field(..., ge=1, le=5, description="Niveau de connaissance financière")
    income_stability: int = Field(..., ge=1, le=5, description="Stabilité des revenus (1=instable, 5=très stable)")
    emergency_fund_months: int = Field(..., ge=0, le=24, description="Mois de fonds d'urgence disponibles")


class InvestorProfileResponse(BaseModel):
    id: int
    client_id: int
    risk_profile: RiskProfile
    investment_horizon_years: int
    monthly_income: float
    monthly_savings: float
    initial_capital: float
    investment_goals: Optional[str]
    score: int
    created_at: datetime

    class Config:
        from_attributes = True


# ── Allocation ────────────────────────────────────────────────────────────────

class AllocationItem(BaseModel):
    asset_class: AssetClass
    percentage: float
    amount: float
    expected_return: float
    volatility: float

    class Config:
        from_attributes = True


class AllocationRecommendation(BaseModel):
    risk_profile: RiskProfile
    score: int
    allocations: List[AllocationItem]
    expected_annual_return: float
    portfolio_volatility: float
    description: str


# ── Portfolio ─────────────────────────────────────────────────────────────────

class PortfolioCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)


class PortfolioResponse(BaseModel):
    id: int
    client_id: int
    name: str
    total_value: float
    is_active: bool
    created_at: datetime
    allocations: List[AllocationItem] = []

    class Config:
        from_attributes = True


# ── Performance Simulation ────────────────────────────────────────────────────

class SimulationRequest(BaseModel):
    horizon_years: int = Field(..., ge=1, le=30)
    initial_value: Optional[float] = Field(None, description="Overrides profile capital if set")
    monthly_contribution: float = Field(0.0, ge=0)


class SimulationResponse(BaseModel):
    id: int
    portfolio_id: int
    horizon_years: int
    initial_value: float
    monthly_contribution: float
    pessimistic_value: float
    realistic_value: float
    optimistic_value: float
    annual_return_rate: float
    created_at: datetime

    class Config:
        from_attributes = True


# ── Misc ──────────────────────────────────────────────────────────────────────

class MessageResponse(BaseModel):
    message: str
