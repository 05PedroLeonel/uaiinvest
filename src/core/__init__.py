"""Núcleo compartilhado: erros customizados, logging, tipos comuns."""

from src.core.errors import (
    DatabaseError,
    ExternalAPIError,
    InvestIAError,
    LLMError,
    LLMRateLimitError,
    LLMTimeoutError,
    ValidationError,
)

__all__ = [
    "InvestIAError",
    "LLMError",
    "LLMRateLimitError",
    "LLMTimeoutError",
    "ExternalAPIError",
    "DatabaseError",
    "ValidationError",
]
