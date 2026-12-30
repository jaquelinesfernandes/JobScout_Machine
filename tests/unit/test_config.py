import pytest

from app.core.config import Settings

BASE = {"SECRET_KEY": "x", "FERNET_KEY": "0" * 44, "_env_file": None}


@pytest.mark.parametrize("prefix", ["postgresql://", "postgres://", "postgresql+psycopg2://"])
def test_url_do_provedor_usa_o_driver_instalado(prefix):
    config = Settings(**BASE, DATABASE_URL=f"{prefix}u:p@host/db?sslmode=require")

    assert config.DATABASE_URL == "postgresql+psycopg2://u:p@host/db?sslmode=require"


def test_sem_url_nem_senha_a_configuracao_falha(monkeypatch):
    monkeypatch.delenv("DB_PASSWORD", raising=False)

    with pytest.raises(ValueError):
        Settings(**BASE, DATABASE_URL="")
