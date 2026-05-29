"""Ponto de entrada da aplicação FastAPI."""
import logging

from fastapi import FastAPI

from app.database import Base, engine
from app.routers import clientes, webhooks

logging.basicConfig(level=logging.INFO)


def create_app() -> FastAPI:
    # Cria as tabelas no banco local (idempotente).
    Base.metadata.create_all(bind=engine)

    app = FastAPI(
        title="Mundo Invest — Client Management & Pipefy Integration",
        version="1.0.0",
        description=(
            "Esqueleto de sistema interno: gerencia clientes/patrimônios e mapeia "
            "as ações para o Pipefy via mutations GraphQL (persistência local)."
        ),
    )
    app.include_router(clientes.router)
    app.include_router(webhooks.router)

    @app.get("/health", tags=["infra"])
    def health() -> dict:
        return {"status": "ok"}

    return app


app = create_app()
