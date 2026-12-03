"""Wrapper async do SDK `anthropic` para a uAIInvest.

Responsabilidades (Seção 11 do CLAUDE.md):
- `max_tokens` sempre explícito em toda chamada.
- Prompt caching automático quando o system prompt passa de ~1024 tokens
  (usando `cache_control: ephemeral`).
- Retry com backoff exponencial via `tenacity` (3 tentativas, espera 2^n s),
  capturando `RateLimitError` e `APITimeoutError` e relançando como
  `LLMRateLimitError` / `LLMTimeoutError`.
- Log estruturado de cada chamada: modelo, tokens, latência, custo, request_id.
- Instrumentação de custo via `calculate_cost`.

`MockLLMClient` implementa a mesma interface para testes — nunca chama a API.
"""

from __future__ import annotations

import time
from abc import ABC, abstractmethod
from typing import Any

import anthropic
from pydantic import BaseModel, Field
from tenacity import (
    AsyncRetrying,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)
from tenacity.wait import wait_base

from src.core.errors import LLMError, LLMRateLimitError, LLMTimeoutError
from src.core.logging import get_logger
from src.llm.call_log import Agent
from src.llm.costs import calculate_cost

logger = get_logger(__name__)

#: Estimativa grosseira de tokens por caractere (heurística ~4 chars/token).
#: Só decide se vale anexar cache_control; a API é a fonte real de contagem.
_CHARS_PER_TOKEN = 4
#: Limiar do CLAUDE.md (Seção 11): cachear system prompt acima disto.
_CACHE_MIN_TOKENS = 1024


class LLMResponse(BaseModel):
    """Resposta normalizada de uma chamada ao Claude."""

    text: str
    model: str
    stop_reason: str | None = None
    tokens_in: int = Field(ge=0)
    tokens_out: int = Field(ge=0)
    cache_write_tokens: int = Field(default=0, ge=0)
    cache_read_tokens: int = Field(default=0, ge=0)
    latency_ms: int = Field(ge=0)
    cost_usd: float = Field(ge=0.0)


class LLMClient(ABC):
    """Interface abstrata do cliente LLM.

    Dependências externas ficam atrás de interfaces (Seção 13.1) — facilita
    teste e troca. Produção usa `AnthropicClient`; testes usam `MockLLMClient`.
    """

    @abstractmethod
    async def complete(
        self,
        *,
        model: str,
        messages: list[dict[str, Any]],
        max_tokens: int,
        system: str | None = None,
        agent: Agent = "support",
        user_id: str | None = None,
        request_id: str | None = None,
    ) -> LLMResponse:
        """Faz uma chamada de completude (não-streaming) ao modelo.

        `max_tokens` é obrigatório e explícito (Seção 11, regra 4).
        """
        raise NotImplementedError


def _estimate_tokens(text: str) -> int:
    """Estimativa grosseira de tokens a partir do tamanho em caracteres."""
    return len(text) // _CHARS_PER_TOKEN


def _build_system_param(system: str | None) -> list[dict[str, Any]] | None:
    """Monta o parâmetro `system` com cache_control quando vale a pena.

    Retorna `None` se não há system prompt. Anexa `cache_control: ephemeral`
    ao bloco quando a estimativa passa de ~1024 tokens (Seção 11, regra 1).
    """
    if not system:
        return None
    block: dict[str, Any] = {"type": "text", "text": system}
    if _estimate_tokens(system) > _CACHE_MIN_TOKENS:
        block["cache_control"] = {"type": "ephemeral"}
    return [block]


class AnthropicClient(LLMClient):
    """Implementação real sobre `anthropic.AsyncAnthropic`."""

    def __init__(
        self,
        *,
        api_key: str | None = None,
        client: anthropic.AsyncAnthropic | None = None,
        max_attempts: int = 3,
        retry_wait: wait_base | None = None,
    ) -> None:
        """Cria o cliente.

        Args:
            api_key: chave da Anthropic. Ignorada se `client` for fornecido.
            client: instância injetável (usado em testes de integração).
            max_attempts: tentativas de retry (default 3, Seção 11).
            retry_wait: estratégia de espera do tenacity. Default: backoff
                exponencial base 2 (2^n segundos). Testes injetam espera zero.
        """
        if client is not None:
            self._client = client
        else:
            self._client = anthropic.AsyncAnthropic(api_key=api_key)
        self._max_attempts = max_attempts
        self._retry_wait: wait_base = retry_wait or wait_exponential(
            multiplier=1, exp_base=2, min=2, max=30
        )

    async def complete(
        self,
        *,
        model: str,
        messages: list[dict[str, Any]],
        max_tokens: int,
        system: str | None = None,
        agent: Agent = "support",
        user_id: str | None = None,
        request_id: str | None = None,
    ) -> LLMResponse:
        create_kwargs: dict[str, Any] = {
            "model": model,
            "max_tokens": max_tokens,
            "messages": messages,
        }
        system_param = _build_system_param(system)
        if system_param is not None:
            create_kwargs["system"] = system_param

        started = time.perf_counter()
        message = await self._create_with_retry(create_kwargs)
        latency_ms = int((time.perf_counter() - started) * 1000)

        response = self._to_response(model, message, latency_ms)

        # Log estruturado — SEM conteúdo de mensagem (Seção 13.2).
        logger.info(
            "llm_call",
            agent=agent,
            model=model,
            request_id=request_id,
            tokens_in=response.tokens_in,
            tokens_out=response.tokens_out,
            cache_write_tokens=response.cache_write_tokens,
            cache_read_tokens=response.cache_read_tokens,
            latency_ms=response.latency_ms,
            cost_usd=round(response.cost_usd, 6),
        )
        return response

    async def _create_with_retry(self, create_kwargs: dict[str, Any]) -> Any:
        """Chama messages.create com retry e converte exceções da Anthropic.

        Retenta apenas rate limit e timeout (Seção 11, regra 6). Após esgotar,
        relança como erro customizado da uAIInvest.
        """
        # A tipagem do SDK usa overloads; kwargs dinâmicos → tratamos como Any.
        create: Any = self._client.messages.create
        try:
            async for attempt in AsyncRetrying(
                stop=stop_after_attempt(self._max_attempts),
                wait=self._retry_wait,
                retry=retry_if_exception_type(
                    (anthropic.RateLimitError, anthropic.APITimeoutError)
                ),
                reraise=True,
            ):
                with attempt:
                    return await create(**create_kwargs)
        except anthropic.RateLimitError as exc:
            raise LLMRateLimitError("Rate limit da API do Claude após retries") from exc
        except anthropic.APITimeoutError as exc:
            raise LLMTimeoutError("Timeout da API do Claude após retries") from exc
        except anthropic.APIError as exc:
            raise LLMError(f"Erro da API do Claude: {exc}") from exc
        # Inalcançável (reraise=True sempre sai pelo return ou por except acima),
        # mas mantém o mypy satisfeito quanto ao caminho de retorno.
        raise LLMError("Falha inesperada na chamada ao Claude")

    @staticmethod
    def _to_response(model: str, message: Any, latency_ms: int) -> LLMResponse:
        """Converte a resposta do SDK numa `LLMResponse` normalizada."""
        text = "".join(
            block.text for block in message.content if getattr(block, "type", None) == "text"
        )
        usage = message.usage
        tokens_in = int(getattr(usage, "input_tokens", 0) or 0)
        tokens_out = int(getattr(usage, "output_tokens", 0) or 0)
        cache_write = int(getattr(usage, "cache_creation_input_tokens", 0) or 0)
        cache_read = int(getattr(usage, "cache_read_input_tokens", 0) or 0)
        cost = calculate_cost(model, tokens_in, tokens_out, cache_write, cache_read)
        return LLMResponse(
            text=text,
            model=model,
            stop_reason=getattr(message, "stop_reason", None),
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            cache_write_tokens=cache_write,
            cache_read_tokens=cache_read,
            latency_ms=latency_ms,
            cost_usd=cost,
        )


class MockLLMClient(LLMClient):
    """Cliente falso para testes — NUNCA chama a API real.

    Ecoa a última mensagem do usuário e calcula custo de forma consistente
    com `calculate_cost`, para que os testes exercitem o caminho de custo
    sem tocar a rede.
    """

    def __init__(self, *, reply: str | None = None) -> None:
        #: Se definido, sempre responde com este texto fixo (útil em asserts).
        self._reply = reply
        #: Histórico de chamadas recebidas (inspeção nos testes).
        self.calls: list[dict[str, Any]] = []

    async def complete(
        self,
        *,
        model: str,
        messages: list[dict[str, Any]],
        max_tokens: int,
        system: str | None = None,
        agent: Agent = "support",
        user_id: str | None = None,
        request_id: str | None = None,
    ) -> LLMResponse:
        self.calls.append(
            {
                "model": model,
                "messages": messages,
                "max_tokens": max_tokens,
                "system": system,
                "agent": agent,
                "user_id": user_id,
                "request_id": request_id,
            }
        )
        last_user = _last_user_text(messages)
        text = self._reply if self._reply is not None else f"eco: {last_user}"

        tokens_in = _estimate_tokens((system or "") + last_user)
        tokens_out = _estimate_tokens(text)
        cost = calculate_cost(model, tokens_in, tokens_out)
        return LLMResponse(
            text=text,
            model=model,
            stop_reason="end_turn",
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            latency_ms=0,
            cost_usd=cost,
        )


def _last_user_text(messages: list[dict[str, Any]]) -> str:
    """Extrai o texto da última mensagem de papel 'user'."""
    for msg in reversed(messages):
        if msg.get("role") == "user":
            content = msg.get("content", "")
            if isinstance(content, str):
                return content
            if isinstance(content, list):
                parts = [
                    part.get("text", "")
                    for part in content
                    if isinstance(part, dict) and part.get("type") == "text"
                ]
                return " ".join(parts)
    return ""
