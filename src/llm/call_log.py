"""Modelo Pydantic do registro de chamada à API do Claude.

Toda chamada ao Claude gera uma entrada `LLMCallLogEntry` que é persistida
na tabela `LLMCallLog` (ver src/data/models.py). Isso instrumenta custo,
latência e uso de tokens por usuário e por agente (Seção 11 do CLAUDE.md).

NÃO inclui conteúdo de mensagem — apenas metadados (Seção 13.2: nunca logar
conteúdo do usuário).
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field

#: Qual agente originou a chamada.
Agent = Literal["research", "support"]


class LLMCallLogEntry(BaseModel):
    """Registro imutável de uma chamada à API do Claude."""

    user_id: str | None = None
    agent: Agent
    model: str
    tokens_in: int = Field(ge=0)
    tokens_out: int = Field(ge=0)
    cache_write_tokens: int = Field(default=0, ge=0)
    cache_read_tokens: int = Field(default=0, ge=0)
    latency_ms: int = Field(ge=0)
    cost_usd: float = Field(ge=0.0)
    request_id: str | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
