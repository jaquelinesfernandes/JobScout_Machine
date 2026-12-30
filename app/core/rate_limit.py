from fastapi import Request
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.core.config import settings


def client_ip(request: Request) -> str:
    if settings.CLIENT_IP_HEADER:
        value = request.headers.get(settings.CLIENT_IP_HEADER)
        if value:
            return value.strip()
    return get_remote_address(request)


def everyone(request: Request) -> str:
    """Chave única: teto global que vale mesmo se o IP for falsificado."""
    return "todos"


# Há um só processo, então a contagem em memória basta
limiter = Limiter(key_func=client_ip, storage_uri="memory://")
