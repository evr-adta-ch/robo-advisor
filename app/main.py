from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.v1.router import api_router
from app.db.session import Base, engine

# Create all tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
## 🤖 Robo-Advisor API

API REST simulant un service de Robo-Advisor pour la gestion de portefeuilles d'investissement.

### Fonctionnalités
- **Authentification JWT** — inscription, connexion, tokens Bearer
- **Profil investisseur** — questionnaire de risque, score 0-100, profil automatique
- **Recommandation d'allocation** — 5 profils (conservateur → agressif), 6 classes d'actifs
- **Gestion de portefeuilles** — création, consultation, archivage
- **Simulation de rendement** — scénarios pessimiste / réaliste / optimiste

### Workflow typique
1. `POST /api/v1/auth/register` — créer un compte
2. `POST /api/v1/auth/login` — obtenir le token JWT
3. `POST /api/v1/profiles/` — compléter le questionnaire de risque
4. `GET  /api/v1/profiles/recommendation` — voir l'allocation recommandée
5. `POST /api/v1/portfolios/` — créer un portefeuille
6. `POST /api/v1/portfolios/{id}/simulations` — simuler la performance
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/", tags=["Health"])
def root():
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "redoc": "/redoc",
    }


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok", "environment": settings.ENVIRONMENT}
