from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.core.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Tabelas gerenciadas pelo Alembic: execute `alembic upgrade head` antes de iniciar
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    docs_url="/api/docs" if settings.DEBUG else None,
    redoc_url=None,
    lifespan=lifespan,
)

# Montado após criar o diretório static/
# app.mount("/static", StaticFiles(directory="static"), name="static")
