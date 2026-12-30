import secrets

from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from app.core.config import settings
from app.core.security import hash_password, verify_password
from app.models import User

# Usado quando o e-mail não existe, para o tempo de resposta não revelar isso
_DUMMY_HASH = hash_password("senha-que-nao-e-de-ninguem")


class EmailAlreadyRegistered(Exception):
    pass


def is_valid_invite(code: str) -> bool:
    expected = settings.INVITE_CODE.strip()
    # compare_digest evita revelar o código pelo tempo de resposta
    return bool(expected) and secrets.compare_digest(code.strip().encode(), expected.encode())


def register_user(session: Session, name: str, email: str, password: str) -> User:
    user = User(name=name, email=email, password_hash=hash_password(password))
    session.add(user)
    try:
        session.commit()
    except IntegrityError as exc:
        # A restrição de unicidade cobre também dois cadastros simultâneos
        session.rollback()
        raise EmailAlreadyRegistered from exc
    session.refresh(user)
    return user


def authenticate(session: Session, email: str, password: str) -> User | None:
    user = session.exec(select(User).where(User.email == email)).first()
    password_ok = verify_password(password, user.password_hash if user else _DUMMY_HASH)
    if user is None or not password_ok or not user.is_active:
        return None
    return user
