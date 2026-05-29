"""Configuração da conexão com o banco local (SQLite)."""
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

# Banco local em arquivo. Em testes, sobrescrevemos a engine/dependência.
DATABASE_URL = "sqlite:///./mundo_invest.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # exigido pelo SQLite com FastAPI
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """Base declarativa para os modelos ORM."""


def get_db() -> Generator[Session, None, None]:
    """Dependência do FastAPI: abre uma sessão por request e garante o fechamento."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
