from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.schemas import Token, ClientCreate, ClientResponse
from app.services.client_service import authenticate_client, create_client, get_client_by_email
from app.core.security import create_access_token

router = APIRouter(prefix="/auth", tags=["Authentification"])


@router.post(
    "/register",
    response_model=ClientResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Créer un compte client",
)
def register(data: ClientCreate, db: Session = Depends(get_db)):
    """Enregistre un nouveau client. L'email doit être unique."""
    if get_client_by_email(db, data.email):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Un compte avec cet email existe déjà.",
        )
    return create_client(db, data)


@router.post(
    "/login",
    response_model=Token,
    summary="Obtenir un token JWT",
)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Authentification OAuth2 — renvoie un Bearer token JWT."""
    client = authenticate_client(db, form.username, form.password)
    if not client:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token({"sub": str(client.id)})
    return Token(access_token=token)
