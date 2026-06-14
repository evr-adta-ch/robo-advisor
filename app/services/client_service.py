from sqlalchemy.orm import Session
from typing import Optional
from app.models.models import Client
from app.schemas.schemas import ClientCreate
from app.core.security import get_password_hash, verify_password


def create_client(db: Session, data: ClientCreate) -> Client:
    client = Client(
        email=data.email,
        hashed_password=get_password_hash(data.password),
        first_name=data.first_name,
        last_name=data.last_name,
        age=data.age,
    )
    db.add(client)
    db.commit()
    db.refresh(client)
    return client


def get_client_by_email(db: Session, email: str) -> Optional[Client]:
    return db.query(Client).filter(Client.email == email).first()


def get_client_by_id(db: Session, client_id: int) -> Optional[Client]:
    return db.query(Client).filter(Client.id == client_id).first()


def authenticate_client(db: Session, email: str, password: str) -> Optional[Client]:
    client = get_client_by_email(db, email)
    if client and verify_password(password, client.hashed_password):
        return client
    return None
