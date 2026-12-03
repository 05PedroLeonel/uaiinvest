"""Wrapper do SDK Anthropic.

Este é o **único** módulo que conhece IDs de modelo Claude. Nenhum outro
módulo importa IDs diretamente — sempre via as constantes daqui (Seção 11
do CLAUDE.md).
"""

from src.llm.call_log import LLMCallLogEntry
from src.llm.client import (
    AnthropicClient,
    LLMClient,
    LLMResponse,
    MockLLMClient,
)
from src.llm.constants import HAIKU, OPUS, SONNET
from src.llm.costs import calculate_cost

__all__ = [
    "HAIKU",
    "OPUS",
    "SONNET",
    "AnthropicClient",
    "LLMCallLogEntry",
    "LLMClient",
    "LLMResponse",
    "MockLLMClient",
    "calculate_cost",
]
