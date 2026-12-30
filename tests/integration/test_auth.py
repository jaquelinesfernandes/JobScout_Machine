import pytest
from sqlmodel import select

from app.core.config import settings
from app.core.security import decode_token
from app.models import User

USER = {
    "name": "Pessoa Teste",
    "email": "pessoa@example.com",
    "password": "senha-correta",
    "invite_code": "convite-de-teste",
}
CREDENTIALS = {"email": USER["email"], "password": USER["password"]}


def register(client, **changes):
    return client.post("/api/auth/register", json=USER | changes)


def login(client, **changes):
    return client.post("/api/auth/login", json=CREDENTIALS | changes)


def test_registro_cria_usuario_sem_expor_a_senha(client, session):
    response = register(client, email="Pessoa@Example.com")

    assert response.status_code == 201
    assert set(response.json()) == {"id", "name", "email", "created_at"}
    assert response.json()["email"] == USER["email"]
    user = session.exec(select(User)).one()
    assert user.password_hash.startswith("$2b$12$")


@pytest.mark.parametrize("code", ["errado", "", "código-não-ascii"])
def test_convite_invalido_e_recusado(client, session, code):
    assert register(client, invite_code=code).status_code == 403
    assert session.exec(select(User)).first() is None


def test_registro_sem_o_campo_de_convite_e_recusado(client):
    data = {k: v for k, v in USER.items() if k != "invite_code"}

    assert client.post("/api/auth/register", json=data).status_code == 422


@pytest.mark.parametrize("configured", ["", "   "])
def test_sem_codigo_configurado_o_cadastro_fica_fechado(client, monkeypatch, configured):
    monkeypatch.setattr(settings, "INVITE_CODE", configured)

    assert register(client, invite_code=configured).status_code == 403


def test_sem_convite_nao_se_descobre_email_cadastrado(client):
    register(client)

    assert register(client, invite_code="errado").status_code == 403


def test_email_repetido_e_recusado(client):
    register(client)

    assert register(client, email="PESSOA@example.com").status_code == 409


@pytest.mark.parametrize(
    "changes",
    [{"email": "invalido"}, {"password": "curta"}, {"password": "á" * 40}, {"name": "   "}],
)
def test_registro_invalido_nao_devolve_a_senha(client, changes):
    response = register(client, **changes)

    assert response.status_code == 422
    assert changes.get("password", USER["password"]) not in response.text


def test_login_devolve_os_dois_tokens(client):
    user_id = register(client).json()["id"]

    tokens = login(client, email="PESSOA@example.com").json()

    assert decode_token(tokens["access_token"])["sub"] == user_id
    assert decode_token(tokens["refresh_token"], expected_type="refresh")["sub"] == user_id


def test_senha_errada_e_email_inexistente_respondem_igual(client):
    register(client)

    wrong_password = login(client, password="senha-errada")
    unknown_email = login(client, email="ninguem@example.com")

    assert wrong_password.status_code == unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json()


def test_usuario_inativo_nao_entra(client, session):
    register(client)
    user = session.exec(select(User)).one()
    user.is_active = False
    session.add(user)
    session.commit()

    assert login(client).status_code == 401


def test_senha_longa_demais_no_login_nao_quebra(client):
    assert login(client, password="a" * 100).status_code == 422


def test_login_limita_tentativas(client):
    statuses = [login(client, password="senha-errada").status_code for _ in range(6)]

    assert statuses == [401] * 5 + [429]


def test_teto_global_vale_mesmo_trocando_o_ip(client, monkeypatch):
    monkeypatch.setattr(settings, "CLIENT_IP_HEADER", "True-Client-IP")

    statuses = [
        client.post(
            "/api/auth/login", json=CREDENTIALS, headers={"True-Client-IP": f"10.0.0.{n}"}
        ).status_code
        for n in range(31)
    ]

    assert statuses == [401] * 30 + [429]
