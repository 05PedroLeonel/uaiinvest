"""Teste de integração do endpoint de saúde."""

from __future__ import annotations

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_returns_200(app_client: AsyncClient) -> None:
    resp = await app_client.get("/health")

    assert resp.status_code == 200
    body = resp.json()
    assert body == {"status": "ok", "db": "ok", "redis": "ok"}
    # Middleware de request_id devolve o header.
    assert resp.headers.get("X-Request-ID")
