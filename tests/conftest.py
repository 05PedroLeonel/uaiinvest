"""Fixtures compartilhadas dos testes.

Estratégia (Fase 1): banco SQLite async em memória (StaticPool → conexão única
compartilhada entre sessões), Redis falso e `MockLLMClient`. Nenhum serviço
externo real é tocado. As dependencies do FastAPI são sobrescritas para
apontar para a sessão de teste e o Redis falso.
"""

from __future__ import annotations

import os

# Variáveis obrigatórias definidas ANTES de importar qualquer módulo de src
# (o Settings falha se faltarem — Seção 1 do CLAUDE.md).
os.environ.setdefault("ANTHROPIC_API_KEY", "test-key-not-real")
os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")
os.environ.setdefault("DEBUG", "true")
os.environ.setdefault("ENV", "test")

from collections.abc import AsyncIterator
from typing import Any

import pytest
import pytest_asyncio
from asgi_lifespan import LifespanManager
from httpx import ASGITransport, AsyncClient
from sqlalchemy import event
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.pool import StaticPool

from src.data.models import Base
from src.llm import MockLLMClient


class FakeRedis:
    """Redis falso: só implementa o `ping()` usado pelo health check."""

    async def ping(self) -> bool:
        return True


@pytest_asyncio.fixture
async def engine() -> AsyncIterator[object]:
    """Engine SQLite async em memória, com todas as tabelas criadas.

    O SQLite ignora foreign keys por padrão — o Postgres não. Sem o PRAGMA
    abaixo os testes passariam em cenários que quebram em produção com
    `ForeignKeyViolationError` (foi exatamente assim que a violação de FK no
    /support/chat escapou da suíte da Fase 1).
    """
    eng = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        poolclass=StaticPool,
        connect_args={"check_same_thread": False},
    )

    @event.listens_for(eng.sync_engine, "connect")
    def _enable_sqlite_foreign_keys(dbapi_connection: Any, _record: Any) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    async with eng.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield eng
    await eng.dispose()


@pytest_asyncio.fixture
async def session_factory(engine: object) -> async_sessionmaker[AsyncSession]:
    """Factory de sessões ligada ao engine de teste."""
    return async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)  # type: ignore[arg-type]


@pytest_asyncio.fixture
async def db_session(
    session_factory: async_sessionmaker[AsyncSession],
) -> AsyncIterator[AsyncSession]:
    """Sessão async direta para arranjo/verificação nos testes."""
    async with session_factory() as session:
        yield session


@pytest_asyncio.fixture
async def app_client(
    session_factory: async_sessionmaker[AsyncSession],
) -> AsyncIterator[AsyncClient]:
    """Cliente HTTP async contra o app FastAPI, com dependencies sobrescritas."""
    from src.api.main import create_app
    from src.data.cache import get_redis
    from src.data.database import get_session

    app = create_app()

    async def override_get_session() -> AsyncIterator[AsyncSession]:
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session
    app.dependency_overrides[get_redis] = FakeRedis

    async with LifespanManager(app):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            yield client


@pytest.fixture
def mock_llm() -> MockLLMClient:
    """Cliente LLM falso — nunca chama a API real."""
    return MockLLMClient()
