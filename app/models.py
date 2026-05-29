"""Modelos ORM persistidos no banco local."""
from datetime import datetime, timezone

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Cliente(Base):
    """Cliente do Mundo Invest e seu patrimônio investido."""

    __tablename__ = "clientes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nome: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(String, unique=True, index=True, nullable=False)
    tipo_solicitacao: Mapped[str] = mapped_column(String, nullable=False)
    valor_patrimonio: Mapped[int] = mapped_column(Integer, nullable=False)

    status: Mapped[str] = mapped_column(
        String, nullable=False, default="Aguardando Análise"
    )
    prioridade: Mapped[str | None] = mapped_column(String, nullable=True)
    pipefy_card_id: Mapped[str | None] = mapped_column(String, nullable=True)  # card do Pipefy

    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)


class ProcessedEvent(Base):
    """Eventos de webhook já processados (idempotência por event_id)."""

    __tablename__ = "processed_events"

    event_id: Mapped[str] = mapped_column(String, primary_key=True)
    card_id: Mapped[str] = mapped_column(String, nullable=False)
    processed_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)
