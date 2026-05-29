# 🖥️ Demo no terminal — passo a passo (PowerShell)

> Abra o PowerShell na pasta do projeto (`D:\Projetos\TestePipefy`).
> Os comandos usam `.\.venv\Scripts\python.exe` direto, então **não precisa** ativar o venv.

---

## PASSO 0 — Limpar o banco (estado limpo pra demo)

Garante que o cliente "João Silva" ainda não existe (evita erro 409 na gravação):

```powershell
Remove-Item .\mundo_invest.db -ErrorAction SilentlyContinue
```

---

## PASSO 1 — Rodar os testes

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

➡️ Esperado: `9 passed`. Fale dos 3 testes obrigatórios enquanto mostra.

---

## PASSO 2 — Subir a API

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

➡️ Deixe rodando. Aparece `Application startup complete` e
`Uvicorn running on http://127.0.0.1:8000`.

> **Este terminal fica ocupado com o servidor.** Abra um **SEGUNDO terminal**
> (PowerShell) na mesma pasta para os próximos passos.

---

## PASSO 3 — Criar cliente (Fluxo 1)  ➜ no 2º terminal

```powershell
curl.exe -X POST http://127.0.0.1:8000/clientes -H "Content-Type: application/json" --data-binary "@examples/cliente.json"
```

➡️ Esperado: `201` com `"status":"Aguardando Análise"` e um `"pipefy_card_id"`.

> ⚠️ Use `curl.exe` (com o `.exe`). No PowerShell, `curl` puro é outro comando.

---

## PASSO 4 — Disparar o webhook (Fluxo 2)

```powershell
curl.exe -X POST http://127.0.0.1:8000/webhooks/pipefy/card-updated -H "Content-Type: application/json" --data-binary "@examples/webhook.json"
```

➡️ Esperado: `"status":"Processado"` e `"prioridade":"prioridade_alta"`
(250.000 ≥ 200.000).

---

## PASSO 5 — Provar a idempotência (mesmo event_id de novo)

```powershell
curl.exe -i -X POST http://127.0.0.1:8000/webhooks/pipefy/card-updated -H "Content-Type: application/json" --data-binary "@examples/webhook.json"
```

➡️ Esperado: `HTTP/1.1 409 Conflict` — "Evento já foi processado". O `-i` mostra
o código de status no topo.

---

## PASSO 6 — Mostrar a mutation GraphQL no log do Pipefy (opcional, efeito legal)

Volte ao **1º terminal** (o do uvicorn): nos logs aparece a mutation `createCard` /
`updateCardField` que foi "enviada" ao Pipefy. Ótimo pra reforçar o ponto alto.

---

## Encerrar

No terminal do uvicorn, aperte **Ctrl + C**.

---

### 💡 Alternativa visual (em vez dos PASSOS 3–5)
Abra **http://127.0.0.1:8000/docs** no navegador e dispare os endpoints pelo Swagger.
Fica mais bonito no vídeo. Se usar o Swagger, ainda assim mostre o **log da mutation**
no terminal do uvicorn (PASSO 6).
