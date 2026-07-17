"""Custos da API do Claude e cálculo por chamada (Seção 11 do CLAUDE.md).

Todos os valores são em USD por 1 milhão de tokens. A tabela reproduz a
Seção 11 do CLAUDE.md — se a Anthropic mudar preços, atualize aqui (via PR).

`calculate_cost` instrumenta o custo real de cada chamada, salvo em
`LLMCallLog` (regra obrigatória 3 da Seção 11).
"""

from __future__ import annotations

from typing import Final, TypedDict

from src.core.errors import ValidationError
from src.llm.constants import HAIKU, OPUS, SONNET


class ModelCost(TypedDict):
    """Custo em USD por 1M tokens para cada categoria de uso."""

    input: float
    output: float
    cache_write: float
    cache_read: float


#: Tabela de custos por modelo (USD / 1M tokens). Fonte: Seção 11 do CLAUDE.md.
COSTS: Final[dict[str, ModelCost]] = {
    OPUS: {"input": 15.0, "output": 75.0, "cache_write": 18.75, "cache_read": 1.50},
    SONNET: {"input": 3.0, "output": 15.0, "cache_write": 3.75, "cache_read": 0.30},
    HAIKU: {"input": 0.80, "output": 4.0, "cache_write": 1.0, "cache_read": 0.08},
}

_PER_MILLION: Final[float] = 1_000_000.0


def calculate_cost(
    model: str,
    tokens_in: int,
    tokens_out: int,
    cache_write: int = 0,
    cache_read: int = 0,
) -> float:
    """Calcula o custo em USD de uma chamada à API do Claude.

    Args:
        model: ID do modelo (uma das constantes de `src.llm.constants`).
        tokens_in: tokens de input NÃO cacheados (usage.input_tokens).
        tokens_out: tokens de output (usage.output_tokens).
        cache_write: tokens escritos no cache (usage.cache_creation_input_tokens).
        cache_read: tokens lidos do cache (usage.cache_read_input_tokens).

    Returns:
        Custo total em USD.

    Raises:
        ValidationError: se o modelo não estiver na tabela de custos.
    """
    rates = COSTS.get(model)
    if rates is None:
        raise ValidationError(f"Modelo sem tabela de custo: {model!r}")

    total = (
        tokens_in * rates["input"]
        + tokens_out * rates["output"]
        + cache_write * rates["cache_write"]
        + cache_read * rates["cache_read"]
    ) / _PER_MILLION
    return total
