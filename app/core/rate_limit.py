from slowapi import Limiter
from slowapi.util import get_remote_address

from app.core.config import settings

# Se o Redis cair, o limite passa a ser contado em memória em vez de derrubar o login
limiter = Limiter(
    key_func=get_remote_address,
    storage_uri=settings.RATE_LIMIT_STORAGE_URL or settings.REDIS_URL,
    in_memory_fallback_enabled=True,
)
