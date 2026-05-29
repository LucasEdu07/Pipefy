"""Rotas do Fluxo 2: webhook de atualização de card (simulação)."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import WebhookCardUpdated, WebhookResult
from app.services import cliente_service
from app.services.cliente_service import (
    ClienteNaoEncontradoError,
    EventoDuplicadoError,
)
from app.services.pipefy_client import PipefyClient

router = APIRouter(prefix="/webhooks/pipefy", tags=["webhooks"])


@router.post("/card-updated", response_model=WebhookResult)
def card_updated(
    payload: WebhookCardUpdated,
    db: Session = Depends(get_db),
    pipefy: PipefyClient = Depends(PipefyClient),
) -> WebhookResult:
    try:
        cliente = cliente_service.processar_webhook(db, payload, pipefy)
    except EventoDuplicadoError:
        # Evento duplicado: 200 + flag, comportamento idempotente (não reprocessa).
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Evento '{payload.event_id}' já foi processado.",
        )
    except ClienteNaoEncontradoError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cliente não encontrado para o e-mail informado.",
        )

    return WebhookResult(
        event_id=payload.event_id,
        cliente_email=cliente.email,
        status=cliente.status,
        prioridade=cliente.prioridade,
    )

