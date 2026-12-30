from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlmodel import Session

from app.core.database import get_session
from app.core.rate_limit import everyone, limiter
from app.core.security import create_access_token, create_refresh_token
from app.schemas.auth import LoginIn, RegisterIn, TokenOut, UserOut
from app.services import auth as auth_service

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserOut,
    status_code=status.HTTP_201_CREATED,
    summary="Cadastrar usuário",
)
@limiter.limit("10/hour")
@limiter.limit("50/hour", key_func=everyone)
def register(request: Request, data: RegisterIn, session: Session = Depends(get_session)):
    # Antes de consultar o banco: sem convite não se descobre quem tem conta
    if not auth_service.is_valid_invite(data.invite_code):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Código de convite inválido")
    try:
        return auth_service.register_user(session, data.name, data.email, data.password)
    except auth_service.EmailAlreadyRegistered:
        raise HTTPException(status.HTTP_409_CONFLICT, "E-mail já cadastrado") from None


@router.post("/login", response_model=TokenOut, summary="Entrar")
@limiter.limit("5/minute")
@limiter.limit("30/minute", key_func=everyone)
def login(request: Request, data: LoginIn, session: Session = Depends(get_session)):
    user = auth_service.authenticate(session, data.email, data.password)
    if user is None:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "E-mail ou senha inválidos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return TokenOut(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id),
    )
