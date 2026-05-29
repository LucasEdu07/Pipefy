"""Schemas de entrada/saída (Pydantic). Centralizam a validação dos payloads."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# --- Fluxo 1: criação de cliente ---
class ClienteCreate(BaseModel):
    """Payload de entrada para POST /clientes."""

    cliente_nome: str = Field(..., min_length=1)
    cliente_email: EmailStr
    tipo_solicitacao: str = Field(..., min_length=1)
    # ge=0: patrimônio não pode ser negativo.
    valor_patrimonio: int = Field(..., ge=0)


class ClienteResponse(BaseModel):
    """Representação de um cliente devolvida pela API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    email: EmailStr
    tipo_solicitacao: str
    valor_patrimonio: int
    status: str
    prioridade: str | None
    pipefy_card_id: str | None
    created_at: datetime


# --- Fluxo 2: webhook de atualização de card ---
class WebhookCardUpdated(BaseModel):
    """Payload de entrada para POST /webhooks/pipefy/card-updated."""

    event_id: str = Field(..., min_length=1)
    card_id: str = Field(..., min_length=1)
    cliente_email: EmailStr
    timestamp: datetime


class WebhookResult(BaseModel):
    """Resposta do processamento do webhook."""

    event_id: str
    cliente_email: EmailStr
    status: str
    prioridade: str
