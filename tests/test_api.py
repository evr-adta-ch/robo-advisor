"""
Tests unitaires et d'intégration — Robo-Advisor API
Run : pytest tests/ -v
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.db.session import Base, get_db
from app.services.risk_service import compute_risk_score, score_to_profile
from app.schemas.schemas import RiskQuestionnaireInput
from app.models.models import RiskProfile

# ── In-memory SQLite DB for tests ─────────────────────────────────────────────

SQLALCHEMY_TEST_URL = "sqlite:///./test.db"
engine_test = create_engine(SQLALCHEMY_TEST_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine_test)
Base.metadata.create_all(bind=engine_test)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture
def registered_client():
    payload = {
        "email": "test@robo.fr",
        "password": "securepass123",
        "first_name": "Alice",
        "last_name": "Dupont",
        "age": 35,
    }
    resp = client.post("/api/v1/auth/register", json=payload)
    assert resp.status_code == 201
    return payload


@pytest.fixture
def auth_token(registered_client):
    resp = client.post(
        "/api/v1/auth/login",
        data={
            "username": registered_client["email"],
            "password": registered_client["password"],
        },
    )
    assert resp.status_code == 200
    return resp.json()["access_token"]


@pytest.fixture
def auth_headers(auth_token):
    return {"Authorization": f"Bearer {auth_token}"}


@pytest.fixture
def profile_payload():
    return {
        "investment_horizon_years": 15,
        "monthly_income": 4000,
        "monthly_savings": 800,
        "initial_capital": 20000,
        "investment_goals": "Retraite anticipée",
        "loss_tolerance": 3,
        "financial_knowledge": 3,
        "income_stability": 4,
        "emergency_fund_months": 6,
    }


# ── Unit tests: risk service ──────────────────────────────────────────────────

class TestRiskService:
    def test_low_score_gives_conservateur(self):
        q = RiskQuestionnaireInput(
            investment_horizon_years=1,
            monthly_income=2000,
            monthly_savings=0,
            initial_capital=5000,
            loss_tolerance=1,
            financial_knowledge=1,
            income_stability=1,
            emergency_fund_months=0,
        )
        score = compute_risk_score(q)
        assert score < 20
        assert score_to_profile(score) == RiskProfile.CONSERVATEUR

    def test_high_score_gives_agressif(self):
        q = RiskQuestionnaireInput(
            investment_horizon_years=25,
            monthly_income=8000,
            monthly_savings=3000,
            initial_capital=100000,
            loss_tolerance=5,
            financial_knowledge=5,
            income_stability=5,
            emergency_fund_months=12,
        )
        score = compute_risk_score(q)
        assert score >= 80
        assert score_to_profile(score) == RiskProfile.AGRESSIF

    def test_score_capped_at_100(self):
        q = RiskQuestionnaireInput(
            investment_horizon_years=30,
            monthly_income=20000,
            monthly_savings=10000,
            initial_capital=500000,
            loss_tolerance=5,
            financial_knowledge=5,
            income_stability=5,
            emergency_fund_months=24,
        )
        score = compute_risk_score(q)
        assert score <= 100

    def test_profile_thresholds(self):
        assert score_to_profile(0) == RiskProfile.CONSERVATEUR
        assert score_to_profile(19) == RiskProfile.CONSERVATEUR
        assert score_to_profile(20) == RiskProfile.MODERE
        assert score_to_profile(39) == RiskProfile.MODERE
        assert score_to_profile(40) == RiskProfile.EQUILIBRE
        assert score_to_profile(59) == RiskProfile.EQUILIBRE
        assert score_to_profile(60) == RiskProfile.DYNAMIQUE
        assert score_to_profile(79) == RiskProfile.DYNAMIQUE
        assert score_to_profile(80) == RiskProfile.AGRESSIF
        assert score_to_profile(100) == RiskProfile.AGRESSIF


# ── Integration tests: API ────────────────────────────────────────────────────

class TestAuth:
    def test_register_success(self):
        resp = client.post(
            "/api/v1/auth/register",
            json={
                "email": "new@robo.fr",
                "password": "password123",
                "first_name": "Bob",
                "last_name": "Martin",
                "age": 28,
            },
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["email"] == "new@robo.fr"
        assert "hashed_password" not in data

    def test_register_duplicate_email(self, registered_client):
        resp = client.post("/api/v1/auth/register", json=registered_client)
        assert resp.status_code == 409

    def test_login_success(self, registered_client):
        resp = client.post(
            "/api/v1/auth/login",
            data={"username": registered_client["email"], "password": registered_client["password"]},
        )
        assert resp.status_code == 200
        assert "access_token" in resp.json()

    def test_login_wrong_password(self, registered_client):
        resp = client.post(
            "/api/v1/auth/login",
            data={"username": registered_client["email"], "password": "wrongpassword"},
        )
        assert resp.status_code == 401


class TestClients:
    def test_get_me(self, auth_headers):
        resp = client.get("/api/v1/clients/me", headers=auth_headers)
        assert resp.status_code == 200
        assert "email" in resp.json()

    def test_update_me(self, auth_headers):
        resp = client.patch("/api/v1/clients/me", json={"first_name": "Alicia"}, headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["first_name"] == "Alicia"

    def test_unauthorized_without_token(self):
        resp = client.get("/api/v1/clients/me")
        assert resp.status_code == 401


class TestProfiles:
    def test_create_profile(self, auth_headers, profile_payload):
        resp = client.post("/api/v1/profiles/", json=profile_payload, headers=auth_headers)
        assert resp.status_code == 201
        data = resp.json()
        assert "risk_profile" in data
        assert 0 <= data["score"] <= 100

    def test_get_profile(self, auth_headers, profile_payload):
        client.post("/api/v1/profiles/", json=profile_payload, headers=auth_headers)
        resp = client.get("/api/v1/profiles/", headers=auth_headers)
        assert resp.status_code == 200

    def test_get_recommendation(self, auth_headers, profile_payload):
        client.post("/api/v1/profiles/", json=profile_payload, headers=auth_headers)
        resp = client.get("/api/v1/profiles/recommendation", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert "allocations" in data
        total_pct = sum(a["percentage"] for a in data["allocations"])
        assert abs(total_pct - 100) < 0.01

    def test_no_profile_returns_404(self, auth_headers):
        resp = client.get("/api/v1/profiles/", headers=auth_headers)
        assert resp.status_code == 404


class TestPortfolios:
    def test_create_portfolio(self, auth_headers, profile_payload):
        client.post("/api/v1/profiles/", json=profile_payload, headers=auth_headers)
        resp = client.post(
            "/api/v1/portfolios/",
            json={"name": "Mon portefeuille test"},
            headers=auth_headers,
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["name"] == "Mon portefeuille test"
        assert len(data["allocations"]) > 0

    def test_list_portfolios(self, auth_headers, profile_payload):
        client.post("/api/v1/profiles/", json=profile_payload, headers=auth_headers)
        client.post("/api/v1/portfolios/", json={"name": "P1"}, headers=auth_headers)
        resp = client.get("/api/v1/portfolios/", headers=auth_headers)
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_get_portfolio_by_id(self, auth_headers, profile_payload):
        client.post("/api/v1/profiles/", json=profile_payload, headers=auth_headers)
        created = client.post("/api/v1/portfolios/", json={"name": "P2"}, headers=auth_headers).json()
        resp = client.get(f"/api/v1/portfolios/{created['id']}", headers=auth_headers)
        assert resp.status_code == 200


class TestSimulations:
    def test_run_simulation(self, auth_headers, profile_payload):
        client.post("/api/v1/profiles/", json=profile_payload, headers=auth_headers)
        portfolio = client.post(
            "/api/v1/portfolios/", json={"name": "Sim test"}, headers=auth_headers
        ).json()
        resp = client.post(
            f"/api/v1/portfolios/{portfolio['id']}/simulations",
            json={"horizon_years": 10, "monthly_contribution": 200},
            headers=auth_headers,
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["pessimistic_value"] < data["realistic_value"] < data["optimistic_value"]

    def test_list_simulations(self, auth_headers, profile_payload):
        client.post("/api/v1/profiles/", json=profile_payload, headers=auth_headers)
        portfolio = client.post(
            "/api/v1/portfolios/", json={"name": "Sim list"}, headers=auth_headers
        ).json()
        client.post(
            f"/api/v1/portfolios/{portfolio['id']}/simulations",
            json={"horizon_years": 5, "monthly_contribution": 100},
            headers=auth_headers,
        )
        resp = client.get(f"/api/v1/portfolios/{portfolio['id']}/simulations", headers=auth_headers)
        assert resp.status_code == 200
        assert len(resp.json()) >= 1
