"""Endpoint de saúde.

Verifica conexão com o banco e com o Redis. Retorna 200 se ambos OK, 503 se
algum falhar (com o detalhe de qual serviço está degradado no corpo).
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from redis.asyncio import Redis
from redis.exceptions import RedisError
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.schemas import HealthResponse
from src.core.logging import get_logger
from src.data.cache import get_redis
from src.data.database import get_session

logger = get_logger(__name__)

router = APIRouter(tags=["health"])


async def _check_db(session: AsyncSession) -> bool:
    """Executa SELECT 1; True se o banco responder."""
    try:
        await session.execute(text("SELECT 1"))
    except SQLAlchemyError:
        logger.warning("health_db_down")
        return False
    return True


async def _check_redis(redis: Redis) -> bool:
    """Faz PING no Redis; True se responder."""
    try:
        await redis.ping()
    except (RedisError, OSError):
        logger.warning("health_redis_down")
        return False
    return True


@router.get("/health", response_model=HealthResponse)
async def health(
    session: Annotated[AsyncSession, Depends(get_session)],
    redis: Annotated[Redis, Depends(get_redis)],
) -> JSONResponse:
    """Retorna o estado de saúde dos serviços dependentes."""
    db_ok = await _check_db(session)
    redis_ok = await _check_redis(redis)
    all_ok = db_ok and redis_ok

    body = HealthResponse(
        status="ok" if all_ok else "degraded",
        db="ok" if db_ok else "down",
        redis="ok" if redis_ok else "down",
    )
    return JSONResponse(status_code=200 if all_ok else 503, content=body.model_dump())
