from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.v1.deps import get_current_client
from app.schemas.schemas import ClientResponse, ClientUpdate, MessageResponse
from app.models.models import Client

router = APIRouter(prefix="/clients", tags=["Clients"])


@router.get("/me", response_model=ClientResponse, summary="Profil du client connecté")
def get_me(current_client: Client = Depends(get_current_client)):
    return current_client


@router.patch("/me", response_model=ClientResponse, summary="Mettre à jour son profil")
def update_me(
    data: ClientUpdate,
    db: Session = Depends(get_db),
    current_client: Client = Depends(get_current_client),
):
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(current_client, field, value)
    db.commit()
    db.refresh(current_client)
    return current_client


@router.delete("/me", response_model=MessageResponse, summary="Désactiver son compte")
def delete_me(
    db: Session = Depends(get_db),
    current_client: Client = Depends(get_current_client),
):
    current_client.is_active = False
    db.commit()
    return MessageResponse(message="Compte désactivé avec succès.")
