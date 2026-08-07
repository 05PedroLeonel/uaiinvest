"""Testes do wrapper LLM: mock, retry em rate limit, cálculo de custo."""

from __future__ import annotations

from typing import Any, ClassVar

import anthropic
import httpx
import pytest
from tenacity import wait_fixed

from src.core.errors import LLMRateLimitError
from src.llm import HAIKU, SONNET, AnthropicClient, MockLLMClient, calculate_cost
from src.llm.client import _build_system_param

# --- MockLLMClient --------------------------------------------------------


@pytest.mark.asyncio
async def test_mock_client_echoes() -> None:
    client = MockLLMClient()
    resp = await client.complete(
        model=HAIKU,
        messages=[{"role": "user", "content": "olá mundo"}],
        max_tokens=64,
    )
    assert resp.text == "eco: olá mundo"
    assert resp.model == HAIKU
    assert len(client.calls) == 1


# --- Cálculo de custo -----------------------------------------------------


def test_calculate_cost_haiku() -> None:
    # Haiku: input $0.80/1M, output $4/1M. 1M in + 1M out = 4.80 USD.
    cost = calculate_cost(HAIKU, tokens_in=1_000_000, tokens_out=1_000_000)
    assert cost == pytest.approx(4.80)


def test_calculate_cost_with_cache() -> None:
    # Sonnet: cache_write $3.75/1M, cache_read $0.30/1M.
    cost = calculate_cost(
        SONNET,
        tokens_in=0,
        tokens_out=0,
        cache_write=1_000_000,
        cache_read=1_000_000,
    )
    assert cost == pytest.approx(4.05)


def test_calculate_cost_unknown_model_raises() -> None:
    from src.core.errors import ValidationError

    with pytest.raises(ValidationError):
        calculate_cost("modelo-inexistente", 10, 10)


# --- Prompt caching automático --------------------------------------------


def test_cache_control_attached_for_long_system() -> None:
    long_system = "x" * 8000  # ~2000 tokens estimados > limiar de 1024
    param = _build_system_param(long_system)
    assert param is not None
    assert param[0]["cache_control"] == {"type": "ephemeral"}


def test_cache_control_absent_for_short_system() -> None:
    param = _build_system_param("prompt curto")
    assert param is not None
    assert "cache_control" not in param[0]


# --- Retry em rate limit --------------------------------------------------


def _make_rate_limit_error() -> anthropic.RateLimitError:
    request = httpx.Request("POST", "https://api.anthropic.com/v1/messages")
    response = httpx.Response(429, request=request)
    return anthropic.RateLimitError("rate limit", response=response, body=None)


class _FakeMessages:
    def __init__(self) -> None:
        self.calls = 0

    async def create(self, **kwargs: Any) -> Any:
        self.calls += 1
        raise _make_rate_limit_error()


class _FakeAnthropic:
    def __init__(self) -> None:
        self.messages = _FakeMessages()


@pytest.mark.asyncio
async def test_retry_on_rate_limit_then_raises() -> None:
    fake = _FakeAnthropic()
    client = AnthropicClient(
        client=fake,  # type: ignore[arg-type]  # duck-typed fake
        max_attempts=3,
        retry_wait=wait_fixed(0),  # sem espera real nos testes
    )

    with pytest.raises(LLMRateLimitError):
        await client.complete(
            model=HAIKU,
            messages=[{"role": "user", "content": "oi"}],
            max_tokens=16,
        )

    # 3 tentativas antes de desistir (Seção 11, regra 6).
    assert fake.messages.calls == 3


# --- Caminho de sucesso do AnthropicClient --------------------------------


class _Block:
    type = "text"
    text = "resposta do modelo"


class _Usage:
    input_tokens = 100
    output_tokens = 50
    cache_creation_input_tokens = 0
    cache_read_input_tokens = 0


class _Message:
    content: ClassVar[list[_Block]] = [_Block()]
    usage = _Usage()
    stop_reason = "end_turn"


class _OkMessages:
    async def create(self, **kwargs: Any) -> Any:
        return _Message()


class _OkAnthropic:
    def __init__(self) -> None:
        self.messages = _OkMessages()


@pytest.mark.asyncio
async def test_success_path_builds_response_with_cost() -> None:
    client = AnthropicClient(client=_OkAnthropic())  # type: ignore[arg-type]
    resp = await client.complete(
        model=HAIKU,
        messages=[{"role": "user", "content": "oi"}],
        max_tokens=16,
    )
    assert resp.text == "resposta do modelo"
    assert resp.tokens_in == 100
    assert resp.tokens_out == 50
    # 100 * 0.80/1M + 50 * 4/1M
    assert resp.cost_usd == pytest.approx(100 * 0.80 / 1_000_000 + 50 * 4 / 1_000_000)
