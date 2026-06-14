from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Enum, Text
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.db.session import Base


class RiskProfile(str, enum.Enum):
    CONSERVATEUR = "conservateur"
    MODERE = "modere"
    EQUILIBRE = "equilibre"
    DYNAMIQUE = "dynamique"
    AGRESSIF = "agressif"


class AssetClass(str, enum.Enum):
    ACTIONS = "actions"
    OBLIGATIONS = "obligations"
    IMMOBILIER = "immobilier"
    MATIERES_PREMIERES = "matieres_premieres"
    CASH = "cash"
    CRYPTO = "crypto"


# ── Client ────────────────────────────────────────────────────────────────────

class Client(Base):
    __tablename__ = "clients"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    age = Column(Integer, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    profile = relationship("InvestorProfile", back_populates="client", uselist=False, cascade="all, delete-orphan")
    portfolios = relationship("Portfolio", back_populates="client", cascade="all, delete-orphan")


# ── Investor Profile ──────────────────────────────────────────────────────────

class InvestorProfile(Base):
    __tablename__ = "investor_profiles"

    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("clients.id", ondelete="CASCADE"), unique=True)
    risk_profile = Column(Enum(RiskProfile), nullable=False)
    investment_horizon_years = Column(Integer, nullable=False)  # 1–30
    monthly_income = Column(Float, nullable=False)
    monthly_savings = Column(Float, nullable=False)
    initial_capital = Column(Float, nullable=False)
    investment_goals = Column(Text, nullable=True)
    score = Column(Integer, nullable=False)  # 0–100 computed score
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    client = relationship("Client", back_populates="profile")


# ── Portfolio ─────────────────────────────────────────────────────────────────

class Portfolio(Base):
    __tablename__ = "portfolios"

    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("clients.id", ondelete="CASCADE"))
    name = Column(String(200), nullable=False)
    total_value = Column(Float, default=0.0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    client = relationship("Client", back_populates="portfolios")
    allocations = relationship("PortfolioAllocation", back_populates="portfolio", cascade="all, delete-orphan")
    simulations = relationship("PerformanceSimulation", back_populates="portfolio", cascade="all, delete-orphan")


# ── Portfolio Allocation ───────────────────────────────────────────────────────

class PortfolioAllocation(Base):
    __tablename__ = "portfolio_allocations"

    id = Column(Integer, primary_key=True, index=True)
    portfolio_id = Column(Integer, ForeignKey("portfolios.id", ondelete="CASCADE"))
    asset_class = Column(Enum(AssetClass), nullable=False)
    percentage = Column(Float, nullable=False)   # 0–100
    amount = Column(Float, nullable=False)
    expected_return = Column(Float, nullable=False)   # annual %
    volatility = Column(Float, nullable=False)        # annual %

    portfolio = relationship("Portfolio", back_populates="allocations")


# ── Performance Simulation ────────────────────────────────────────────────────

class PerformanceSimulation(Base):
    __tablename__ = "performance_simulations"

    id = Column(Integer, primary_key=True, index=True)
    portfolio_id = Column(Integer, ForeignKey("portfolios.id", ondelete="CASCADE"))
    horizon_years = Column(Integer, nullable=False)
    initial_value = Column(Float, nullable=False)
    monthly_contribution = Column(Float, default=0.0)
    pessimistic_value = Column(Float, nullable=False)
    realistic_value = Column(Float, nullable=False)
    optimistic_value = Column(Float, nullable=False)
    annual_return_rate = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    portfolio = relationship("Portfolio", back_populates="simulations")
