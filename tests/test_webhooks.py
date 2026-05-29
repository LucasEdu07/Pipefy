"""Testes do Fluxo 2: webhook (prioridade + idempotência)."""
import pytest


def _criar_cliente(client, email: str, valor_patrimonio: int):
    return client.post(
        "/clientes",
        json={
            "cliente_nome": "Cliente Teste",
            "cliente_email": email,
            "tipo_solicitacao": "Atualização cadastral",
            "valor_patrimonio": valor_patrimonio,
        },
    )


@pytest.mark.parametrize(
    "valor_patrimonio,prioridade_esperada",
    [
        (250000, "prioridade_alta"),   # >= 200.000
        (200000, "prioridade_alta"),   # limite inclusivo
        (199999, "prioridade_normal"), # < 200.000
        (50000, "prioridade_normal"),
    ],
)
def test_webhook_aplica_regra_de_prioridade(
    client, valor_patrimonio, prioridade_esperada
):
    email = "cliente@example.com"
    assert _criar_cliente(client, email, valor_patrimonio).status_code == 201

    resp = client.post(
        "/webhooks/pipefy/card-updated",
        json={
            "event_id": "evt_123",
            "card_id": "card_456",
            "cliente_email": email,
            "timestamp": "2026-05-18T12:00:00Z",
        },
    )

    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "Processado"
    assert body["prioridade"] == prioridade_esperada


def test_webhook_bloqueia_event_id_duplicado(client):
    email = "joao.silva@example.com"
    _criar_cliente(client, email, 250000)

    evento = {
        "event_id": "evt_dup",
        "card_id": "card_456",
        "cliente_email": email,
        "timestamp": "2026-05-18T12:00:00Z",
    }

    primeiro = client.post("/webhooks/pipefy/card-updated", json=evento)
    assert primeiro.status_code == 200

    # Mesmo event_id -> bloqueado por idempotência.
    segundo = client.post("/webhooks/pipefy/card-updated", json=evento)
    assert segundo.status_code == 409


def test_webhook_cliente_inexistente_retorna_404(client):
    resp = client.post(
        "/webhooks/pipefy/card-updated",
        json={
            "event_id": "evt_x",
            "card_id": "card_x",
            "cliente_email": "ninguem@example.com",
            "timestamp": "2026-05-18T12:00:00Z",
        },
    )
    assert resp.status_code == 404
