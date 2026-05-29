"""Rotas do Fluxo 1: criação de cliente."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import ClienteCreate, ClienteResponse
from app.services import cliente_service
from app.services.cliente_service import ClienteJaExisteError
from app.services.pipefy_client import PipefyClient

router = APIRouter(tags=["clientes"])


@router.post(
    "/clientes",
    response_model=ClienteResponse,
    status_code=status.HTTP_201_CREATED,
)
def criar_cliente(
    payload: ClienteCreate,
    db: Session = Depends(get_db),
    pipefy: PipefyClient = Depends(PipefyClient),
) -> ClienteResponse:
    try:
        cliente = cliente_service.criar_cliente(db, payload, pipefy)
    except ClienteJaExisteError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Já existe um cliente com este e-mail.",
        )
    return cliente
