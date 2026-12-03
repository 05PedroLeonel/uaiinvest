"""Engine async do SQLAlchemy 2.0 e factory de sessões.

`get_session` é a dependency do FastAPI: abre uma sessão por request e a
fecha ao final. Em produção usa `settings.DATABASE_URL` (Postgres+asyncpg);
nos testes a dependency é sobrescrita para uma sessão SQLite async.

Engine e sessionmaker são lazy singletons — criados no primeiro uso, para
não exigir banco durante o import do módulo.
"""

from __future__ import annotations

from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from src.config import get_settings

_engine: AsyncEngine | None = None
_sessionmaker: async_sessionmaker[AsyncSession] | None = None


def get_engine() -> AsyncEngine:
    """Retorna (criando na primeira vez) o engine async singleton."""
    global _engine
    if _engine is None:
        settings = get_settings()
        _engine = create_async_engine(
            settings.database_url,
            echo=False,
            pool_pre_ping=True,
            future=True,
        )
    return _engine


def get_sessionmaker() -> async_sessionmaker[AsyncSession]:
    """Retorna (criando na primeira vez) a factory de sessões singleton."""
    global _sessionmaker
    if _sessionmaker is None:
        _sessionmaker = async_sessionmaker(
            bind=get_engine(),
            expire_on_commit=False,
            class_=AsyncSession,
        )
    return _sessionmaker


async def get_session() -> AsyncIterator[AsyncSession]:
    """Dependency FastAPI: fornece uma sessão async por request."""
    sessionmaker = get_sessionmaker()
    async with sessionmaker() as session:
        yield session
