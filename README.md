# Mundo Invest — Client Management & Pipefy Integration

API que gerencia **clientes** e seus **patrimônios** e mapeia as ações para o **Pipefy**.

A persistência é **local (SQLite)** — não há conexão com os servidores reais do Pipefy.
Porém, as **mutations GraphQL** (`createCard` e `updateCardField`) seguem **rigorosamente**
a documentação oficial e ficam isoladas em
[`app/services/pipefy_client.py`](app/services/pipefy_client.py).

> Doc oficial: [createCard](https://api-docs.pipefy.com/reference/mutations/createCard/) ·
> [updateCardField](https://api-docs.pipefy.com/reference/mutations/updateCardField/)

**Stack:** Python 3.12 · FastAPI · SQLAlchemy + SQLite · pytest

---

## Estrutura (camadas)

Regras de negócio isoladas de HTTP e de banco — `router → service → repository`:

```
app/
├── main.py                  # bootstrap do FastAPI
├── routers/                 # camada HTTP (clientes.py, webhooks.py)
├── services/
│   ├── cliente_service.py   # >>> regras de negócio <<<
│   └── pipefy_client.py     # >>> mutations GraphQL <<<
├── repository.py            # acesso a dados
├── models.py · schemas.py · database.py
tests/                       # 9 testes (pytest)
```

---

## Como rodar

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1      # Windows  (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt

pytest -q                          # testes
uvicorn app.main:app --reload      # API + Swagger em http://127.0.0.1:8000/docs
```

> No Windows, se o `Activate.ps1` for bloqueado, rode
> `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` ou chame direto:
> `.\.venv\Scripts\python.exe -m pytest -q`.

---

## Endpoints

### `POST /clientes` — cria cliente (status inicial `"Aguardando Análise"`)

```bash
curl -X POST http://127.0.0.1:8000/clientes \
  -H "Content-Type: application/json" \
  -d '{"cliente_nome":"João Silva","cliente_email":"joao.silva@example.com","tipo_solicitacao":"Atualização cadastral","valor_patrimonio":250000}'
```

### `POST /webhooks/pipefy/card-updated` — processa o card

```bash
curl -X POST http://127.0.0.1:8000/webhooks/pipefy/card-updated \
  -H "Content-Type: application/json" \
  -d '{"event_id":"evt_123","card_id":"card_456","cliente_email":"joao.silva@example.com","timestamp":"2026-05-18T12:00:00Z"}'
```

**Regras:** patrimônio `>= 200.000` → `prioridade_alta`, senão `prioridade_normal`; status
vira `"Processado"`; reenviar o mesmo `event_id` é bloqueado (`409`, idempotência).

---

## Visão de Produção (AWS)

- **API Gateway + Lambda** expõem os dois endpoints (o mesmo app FastAPI roda em Lambda via
  adaptador, ex.: Mangum); escala automática, sem servidores para gerenciar.
- **Banco:** **DynamoDB** combina com o acesso por chave — `clientes` (PK `cliente_email`)
  e `processed_events` (PK `event_id`). A idempotência vira um `PutItem` com
  `ConditionExpression: attribute_not_exists(event_id)` — escrita condicional atômica que
  elimina corrida. Se houver necessidade de joins/relatórios, **RDS (PostgreSQL)** com
  **RDS Proxy** para o pool de conexões.
- **Webhook desacoplado:** o endpoint apenas valida e enfileira na **SQS**, respondendo
  rápido; um consumidor processa de forma assíncrona, com **retry** e **DLQ**. A
  idempotência protege contra entregas duplicadas (webhooks são "at-least-once").
- **Observabilidade/segredos:** CloudWatch para logs/métricas; token do Pipefy no
  **Secrets Manager**, nunca no código.
