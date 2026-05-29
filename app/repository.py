"""Camada de acesso a dados. Isola as queries do banco das regras de negócio."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Cliente, ProcessedEvent


# --- Clientes ---
def criar_cliente(db: Session, cliente: Cliente) -> Cliente:
    db.add(cliente)
    db.commit()
    db.refresh(cliente)
    return cliente


def buscar_cliente_por_email(db: Session, email: str) -> Cliente | None:
    stmt = select(Cliente).where(Cliente.email == email)
    return db.scalars(stmt).first()


def atualizar_cliente(db: Session, cliente: Cliente) -> Cliente:
    """Persiste alterações feitas em uma instância já anexada à sessão."""
    db.commit()
    db.refresh(cliente)
    return cliente


# --- Eventos processados (idempotência) ---
def evento_ja_processado(db: Session, event_id: str) -> ProcessedEvent | None:
    return db.get(ProcessedEvent, event_id)


def registrar_evento(db: Session, event_id: str, card_id: str) -> ProcessedEvent:
    evento = ProcessedEvent(event_id=event_id, card_id=card_id)
    db.add(evento)
    db.commit()
    return evento
