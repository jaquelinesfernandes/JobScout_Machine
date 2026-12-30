import pytest

from app.core.security import (
    TokenError,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)


def test_senha_confere_apenas_com_a_original():
    hashed = hash_password("senha-correta")

    assert hashed.startswith("$2b$12$")
    assert verify_password("senha-correta", hashed)
    assert not verify_password("senha-errada", hashed)


def test_access_token_e_aceito():
    assert decode_token(create_access_token("u1"))["sub"] == "u1"


def test_refresh_token_e_recusado_como_acesso():
    with pytest.raises(TokenError):
        decode_token(create_refresh_token("u1"))


def test_refresh_token_e_aceito_quando_esperado():
    assert decode_token(create_refresh_token("u1"), expected_type="refresh")["sub"] == "u1"


def test_access_token_e_recusado_como_refresh():
    with pytest.raises(TokenError):
        decode_token(create_access_token("u1"), expected_type="refresh")
