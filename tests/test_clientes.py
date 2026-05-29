"""Testes do Fluxo 1: criação de cliente."""


def test_cria_cliente_com_payload_valido_e_salva_no_banco(client):
    payload = {
        "cliente_nome": "João Silva",
        "cliente_email": "joao.silva@example.com",
        "tipo_solicitacao": "Atualização cadastral",
        "valor_patrimonio": 250000,
    }

    resp = client.post("/clientes", json=payload)

    assert resp.status_code == 201
    body = resp.json()
    assert body["id"] is not None
    assert body["email"] == "joao.silva@example.com"
    assert body["status"] == "Aguardando Análise"
    assert body["prioridade"] is None
    # O createCard (simulado) devolveu um card_id que foi persistido.
    assert body["pipefy_card_id"] is not None

    # Confirma persistência: e-mail duplicado é rejeitado.
    resp2 = client.post("/clientes", json=payload)
    assert resp2.status_code == 409


def test_rejeita_email_invalido(client):
    payload = {
        "cliente_nome": "João Silva",
        "cliente_email": "nao-e-um-email",
        "tipo_solicitacao": "Atualização cadastral",
        "valor_patrimonio": 250000,
    }
    resp = client.post("/clientes", json=payload)
    assert resp.status_code == 422  # erro de validação do Pydantic


def test_rejeita_campos_obrigatorios_ausentes(client):
    resp = client.post("/clientes", json={"cliente_nome": "Fulano"})
    assert resp.status_code == 422
