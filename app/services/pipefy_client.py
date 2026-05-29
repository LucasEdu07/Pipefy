"""
Integração com o Pipefy. Não há chamada HTTP real (persistência é local), mas as
mutations seguem a doc oficial — seria o body de um POST a api.pipefy.com/graphql:
  createCard      -> https://api-docs.pipefy.com/reference/mutations/createCard/
  updateCardField -> https://api-docs.pipefy.com/reference/mutations/updateCardField/
"""
from __future__ import annotations

import logging
import uuid

logger = logging.getLogger("pipefy")


# createCard: cria um card preenchendo campos via fields_attributes [{field_id, field_value}].
CREATE_CARD_MUTATION = """
mutation CreateCard($input: CreateCardInput!) {
  createCard(input: $input) {
    card {
      id
      title
    }
    clientMutationId
  }
}
""".strip()

# updateCardField: atualiza UM campo por chamada (card_id, field_id, new_value).
UPDATE_CARD_FIELD_MUTATION = """
mutation UpdateCardField($input: UpdateCardFieldInput!) {
  updateCardField(input: $input) {
    card {
      id
      title
    }
    success
    clientMutationId
  }
}
""".strip()


class PipefyClient:
    """Encapsula a montagem/envio das mutations para o Pipefy (simulado)."""

    def __init__(self, pipe_id: str = "123456789") -> None:
        # Em produção viria de env var (PIPEFY_PIPE_ID).
        self.pipe_id = pipe_id

    def create_card(
        self, *, cliente_nome: str, cliente_email: str, valor_patrimonio: int
    ) -> dict:
        """Monta e 'envia' a mutation createCard."""
        variables = {
            "input": {
                "pipe_id": self.pipe_id,
                "title": f"Cliente: {cliente_nome}",
                "fields_attributes": [
                    {"field_id": "cliente_nome", "field_value": cliente_nome},
                    {"field_id": "cliente_email", "field_value": cliente_email},
                    {
                        "field_id": "valor_patrimonio",
                        "field_value": str(valor_patrimonio),
                    },
                ],
            }
        }

        response = self._simulate(CREATE_CARD_MUTATION, variables)
        return response["data"]["createCard"]["card"]

    def update_card_field(self, *, card_id: str, field_id: str, new_value: str) -> dict:
        """Monta e 'envia' a mutation updateCardField (um campo)."""
        variables = {
            "input": {
                "card_id": card_id,
                "field_id": field_id,
                "new_value": new_value,
            }
        }
        response = self._simulate(UPDATE_CARD_FIELD_MUTATION, variables)
        return response["data"]["updateCardField"]

    def update_status_e_prioridade(
        self, *, card_id: str, status: str, prioridade: str
    ) -> None:
        """Como updateCardField é por campo, envia duas mutations (status e prioridade)."""
        self.update_card_field(card_id=card_id, field_id="status", new_value=status)
        self.update_card_field(
            card_id=card_id, field_id="prioridade", new_value=prioridade
        )

    def _simulate(self, mutation: str, variables: dict) -> dict:
        """Loga a mutation e devolve uma resposta no formato da API do Pipefy."""
        logger.info("Mutation Pipefy (simulado):\n%s\nvariables=%s", mutation, variables)

        if "createCard" in mutation:
            card_id = f"card_{uuid.uuid4().hex[:12]}"
            title = variables["input"].get("title", "")
            return {
                "data": {
                    "createCard": {
                        "card": {"id": card_id, "title": title},
                        "clientMutationId": None,
                    }
                }
            }

        # updateCardField
        card_id = variables["input"]["card_id"]
        return {
            "data": {
                "updateCardField": {
                    "card": {"id": card_id, "title": ""},
                    "success": True,
                    "clientMutationId": None,
                }
            }
        }
