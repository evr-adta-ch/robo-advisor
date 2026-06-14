from fastapi import APIRouter
from app.api.v1.endpoints import auth, clients, profiles, portfolios, simulations

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(clients.router)
api_router.include_router(profiles.router)
api_router.include_router(portfolios.router)
api_router.include_router(simulations.router)
