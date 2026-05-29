"""Regras de negócio (isoladas de HTTP e banco): orquestra repository + pipefy_client."""
from __future__ import annotations

from sqlalchemy.orm import Session

from app import repository
from app.models import Cliente
from app.schemas import ClienteCreate, WebhookCardUpdated
from app.services.pipefy_client import PipefyClient

# --- Constantes de domínio ---
STATUS_AGUARDANDO_ANALISE = "Aguardando Análise"
STATUS_PROCESSADO = "Processado"
PRIORIDADE_ALTA = "prioridade_alta"
PRIORIDADE_NORMAL = "prioridade_normal"
# Limite (em R$) a partir do qual o cliente é tratado como prioridade alta.
LIMITE_PATRIMONIO_PRIORIDADE = 200_000


# --- Exceções de domínio ---
class ClienteJaExisteError(Exception):
    """Já existe um cliente com o e-mail informado."""


class ClienteNaoEncontradoError(Exception):
    """Nenhum cliente encontrado para o e-mail informado."""


class EventoDuplicadoError(Exception):
    """O event_id do webhook já foi processado (idempotência)."""

    def __init__(self, event_id: str) -> None:
        self.event_id = event_id
        super().__init__(f"Evento '{event_id}' já processado.")


def calcular_prioridade(valor_patrimonio: int) -> str:
    """>= 200.000 -> prioridade_alta; caso contrário -> prioridade_normal."""
    if valor_patrimonio >= LIMITE_PATRIMONIO_PRIORIDADE:
        return PRIORIDADE_ALTA
    return PRIORIDADE_NORMAL


# Fluxo 1 — cria cliente + card no Pipefy
def criar_cliente(
    db: Session, payload: ClienteCreate, pipefy: PipefyClient
) -> Cliente:
    if repository.buscar_cliente_por_email(db, payload.cliente_email):
        raise ClienteJaExisteError(payload.cliente_email)

    cliente = Cliente(
        nome=payload.cliente_nome,
        email=payload.cliente_email,
        tipo_solicitacao=payload.tipo_solicitacao,
        valor_patrimonio=payload.valor_patrimonio,
        status=STATUS_AGUARDANDO_ANALISE,
    )
    cliente = repository.criar_cliente(db, cliente)

    card = pipefy.create_card(
        cliente_nome=cliente.nome,
        cliente_email=cliente.email,
        valor_patrimonio=cliente.valor_patrimonio,
    )
    cliente.pipefy_card_id = card["id"]
    return repository.atualizar_cliente(db, cliente)


# Fluxo 2 — webhook: idempotência + prioridade + updateCardField
def processar_webhook(
    db: Session, payload: WebhookCardUpdated, pipefy: PipefyClient
) -> Cliente:
    # Idempotência: não reprocessa o mesmo event_id.
    if repository.evento_ja_processado(db, payload.event_id):
        raise EventoDuplicadoError(payload.event_id)

    cliente = repository.buscar_cliente_por_email(db, payload.cliente_email)
    if cliente is None:
        raise ClienteNaoEncontradoError(payload.cliente_email)

    prioridade = calcular_prioridade(cliente.valor_patrimonio)

    # Update no Pipefy (status "Processado" + prioridade).
    pipefy.update_status_e_prioridade(
        card_id=payload.card_id,
        status=STATUS_PROCESSADO,
        prioridade=prioridade,
    )

    # Atualiza o banco local e marca o evento como processado.
    cliente.status = STATUS_PROCESSADO
    cliente.prioridade = prioridade
    if cliente.pipefy_card_id is None:
        cliente.pipefy_card_id = payload.card_id
    cliente = repository.atualizar_cliente(db, cliente)
    repository.registrar_evento(db, payload.event_id, payload.card_id)

    return cliente
