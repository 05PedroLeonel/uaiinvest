"""Cliente Redis async (cache, rate-limit e pub/sub dos cards do Pesquisa).

`get_redis` é usado como dependency do FastAPI. Em testes, a dependency é
sobrescrita por um fake que implementa `ping()` — nenhum Redis real sobe.

Lazy singleton: o cliente só é criado no primeiro uso.
"""

from __future__ import annotations

from redis.asyncio import Redis, from_url

from src.config import get_settings

_redis: Redis | None = None


def get_redis() -> Redis:
    """Retorna (criando na primeira vez) o cliente Redis async singleton."""
    global _redis
    if _redis is None:
        settings = get_settings()
        _redis = from_url(settings.redis_url, decode_responses=True)
    return _redis
