"""
Service de scoring et de recommandation d'allocation selon le profil de risque.
"""
from typing import Dict, List
from app.models.models import RiskProfile, AssetClass
from app.schemas.schemas import AllocationItem, AllocationRecommendation, RiskQuestionnaireInput


# ── Scoring ───────────────────────────────────────────────────────────────────

def compute_risk_score(q: RiskQuestionnaireInput) -> int:
    """
    Compute a 0-100 risk score from questionnaire inputs.
    Higher score → more risk tolerance.
    """
    score = 0

    # Horizon (max 25 pts)
    if q.investment_horizon_years >= 20:
        score += 25
    elif q.investment_horizon_years >= 10:
        score += 18
    elif q.investment_horizon_years >= 5:
        score += 10
    else:
        score += 3

    # Loss tolerance (max 20 pts)
    score += q.loss_tolerance * 4

    # Financial knowledge (max 15 pts)
    score += q.financial_knowledge * 3

    # Income stability (max 15 pts)
    score += q.income_stability * 3

    # Emergency fund (max 10 pts)
    score += min(q.emergency_fund_months, 6) * (10 // 6)

    # Savings ratio (max 15 pts)
    if q.monthly_income > 0:
        ratio = q.monthly_savings / q.monthly_income
        if ratio >= 0.30:
            score += 15
        elif ratio >= 0.20:
            score += 11
        elif ratio >= 0.10:
            score += 6
        else:
            score += 2

    return min(score, 100)


def score_to_profile(score: int) -> RiskProfile:
    if score < 20:
        return RiskProfile.CONSERVATEUR
    elif score < 40:
        return RiskProfile.MODERE
    elif score < 60:
        return RiskProfile.EQUILIBRE
    elif score < 80:
        return RiskProfile.DYNAMIQUE
    else:
        return RiskProfile.AGRESSIF


# ── Allocation Templates ──────────────────────────────────────────────────────

ALLOCATION_TEMPLATES: Dict[RiskProfile, Dict] = {
    RiskProfile.CONSERVATEUR: {
        "description": (
            "Portefeuille à faible risque axé sur la préservation du capital. "
            "Majoritairement composé d'obligations et de liquidités."
        ),
        "allocations": {
            AssetClass.OBLIGATIONS: {"pct": 50, "ret": 2.5, "vol": 3.0},
            AssetClass.CASH: {"pct": 25, "ret": 1.0, "vol": 0.5},
            AssetClass.IMMOBILIER: {"pct": 15, "ret": 3.5, "vol": 5.0},
            AssetClass.ACTIONS: {"pct": 10, "ret": 6.0, "vol": 15.0},
        },
    },
    RiskProfile.MODERE: {
        "description": (
            "Portefeuille équilibré avec une préférence pour la sécurité. "
            "Mix obligations/actions avec une part immobilière."
        ),
        "allocations": {
            AssetClass.OBLIGATIONS: {"pct": 40, "ret": 2.5, "vol": 3.0},
            AssetClass.ACTIONS: {"pct": 25, "ret": 7.0, "vol": 15.0},
            AssetClass.IMMOBILIER: {"pct": 20, "ret": 4.0, "vol": 6.0},
            AssetClass.CASH: {"pct": 10, "ret": 1.0, "vol": 0.5},
            AssetClass.MATIERES_PREMIERES: {"pct": 5, "ret": 4.0, "vol": 12.0},
        },
    },
    RiskProfile.EQUILIBRE: {
        "description": (
            "Portefeuille équilibré actions/obligations offrant un bon compromis "
            "rendement/risque sur le moyen terme."
        ),
        "allocations": {
            AssetClass.ACTIONS: {"pct": 40, "ret": 7.5, "vol": 16.0},
            AssetClass.OBLIGATIONS: {"pct": 30, "ret": 2.5, "vol": 3.0},
            AssetClass.IMMOBILIER: {"pct": 15, "ret": 4.0, "vol": 6.0},
            AssetClass.MATIERES_PREMIERES: {"pct": 10, "ret": 4.5, "vol": 14.0},
            AssetClass.CASH: {"pct": 5, "ret": 1.0, "vol": 0.5},
        },
    },
    RiskProfile.DYNAMIQUE: {
        "description": (
            "Portefeuille orienté croissance avec une forte exposition aux actions "
            "et actifs alternatifs pour maximiser le rendement à long terme."
        ),
        "allocations": {
            AssetClass.ACTIONS: {"pct": 60, "ret": 8.0, "vol": 18.0},
            AssetClass.IMMOBILIER: {"pct": 15, "ret": 5.0, "vol": 7.0},
            AssetClass.OBLIGATIONS: {"pct": 10, "ret": 2.5, "vol": 3.0},
            AssetClass.MATIERES_PREMIERES: {"pct": 10, "ret": 5.0, "vol": 15.0},
            AssetClass.CRYPTO: {"pct": 5, "ret": 20.0, "vol": 60.0},
        },
    },
    RiskProfile.AGRESSIF: {
        "description": (
            "Portefeuille haute performance pour investisseurs expérimentés. "
            "Forte volatilité, rendements potentiels élevés sur un horizon long."
        ),
        "allocations": {
            AssetClass.ACTIONS: {"pct": 70, "ret": 9.0, "vol": 20.0},
            AssetClass.CRYPTO: {"pct": 15, "ret": 25.0, "vol": 70.0},
            AssetClass.MATIERES_PREMIERES: {"pct": 10, "ret": 6.0, "vol": 18.0},
            AssetClass.IMMOBILIER: {"pct": 5, "ret": 5.0, "vol": 7.0},
        },
    },
}


def build_allocation_recommendation(
    profile: RiskProfile,
    score: int,
    capital: float,
) -> AllocationRecommendation:
    template = ALLOCATION_TEMPLATES[profile]
    items: List[AllocationItem] = []
    weighted_return = 0.0
    weighted_variance = 0.0

    for asset_class, params in template["allocations"].items():
        pct = params["pct"]
        amount = capital * pct / 100
        items.append(
            AllocationItem(
                asset_class=asset_class,
                percentage=pct,
                amount=round(amount, 2),
                expected_return=params["ret"],
                volatility=params["vol"],
            )
        )
        w = pct / 100
        weighted_return += w * params["ret"]
        weighted_variance += (w * params["vol"]) ** 2

    return AllocationRecommendation(
        risk_profile=profile,
        score=score,
        allocations=items,
        expected_annual_return=round(weighted_return, 2),
        portfolio_volatility=round(weighted_variance**0.5, 2),
        description=template["description"],
    )
