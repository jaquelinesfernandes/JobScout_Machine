import os

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine

import app.models  # noqa: F401
from app.core.database import get_session
from app.core.rate_limit import limiter
from app.main import app as fastapi_app


@pytest.fixture(scope="session")
def engine():
    # Banco descartável: as tabelas são apagadas ao final
    url = os.environ.get("TEST_DATABASE_URL")
    if not url:
        pytest.skip("defina TEST_DATABASE_URL para rodar os testes de integração")
    engine = create_engine(url)
    SQLModel.metadata.create_all(engine)
    yield engine
    SQLModel.metadata.drop_all(engine)


@pytest.fixture
def session(engine):
    with engine.connect() as connection:
        transaction = connection.begin()
        with Session(bind=connection, join_transaction_mode="create_savepoint") as session:
            yield session
        transaction.rollback()


@pytest.fixture
def client(session):
    fastapi_app.dependency_overrides[get_session] = lambda: session
    limiter.reset()
    yield TestClient(fastapi_app)
    fastapi_app.dependency_overrides.clear()
