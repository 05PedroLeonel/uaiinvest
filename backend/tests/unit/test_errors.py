"""Testes da hierarquia de erros e do exception handler (Seção 13.3)."""

from __future__ import annotations

import pytest
from asgi_lifespan import LifespanManager
from httpx import ASGITransport, AsyncClient

from src.core.errors import (
    DatabaseError,
    ExternalAPIError,
    InvestIAError,
    LLMError,
    LLMRateLimitError,
    LLMTimeoutError,
    ValidationError,
)


def test_hierarchy() -> None:
    # Erros de LLM descendem de LLMError, que descende de InvestIAError.
    assert issubclass(LLMRateLimitError, LLMError)
    assert issubclass(LLMTimeoutError, LLMError)
    assert issubclass(LLMError, InvestIAError)
    assert issubclass(ExternalAPIError, InvestIAError)
    assert issubclass(DatabaseError, InvestIAError)
    assert issubclass(ValidationError, InvestIAError)


def test_http_status_defaults() -> None:
    assert LLMRateLimitError("x").http_status == 429
    assert LLMTimeoutError("x").http_status == 504
    assert LLMError("x").http_status == 502
    assert ExternalAPIError("x").http_status == 502
    assert DatabaseError("x").http_status == 500
    assert ValidationError("x").http_status == 422


def test_http_status_override() -> None:
    # Ex.: perfil não encontrado usa ValidationError com 404.
    err = ValidationError("não encontrado", http_status=404)
    assert err.http_status == 404
    assert err.message == "não encontrado"


@pytest.mark.asyncio
async def test_exception_handler_maps_status() -> None:
    # O handler registrado em create_app mapeia a exceção ao status correto.
    from src.api.main import create_app

    app = create_app()

    @app.get("/_boom")
    async def _boom() -> None:
        raise LLMRateLimitError("estourou o rate limit")

    async with LifespanManager(app):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/_boom")

    assert resp.status_code == 429
    body = resp.json()
    assert body["error"] == "LLMRateLimitError"
    assert body["detail"] == "estourou o rate limit"
    assert "request_id" in body
    assert resp.headers.get("X-Request-ID")
