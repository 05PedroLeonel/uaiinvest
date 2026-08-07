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
    "DatabaseError",
    "ExternalAPIError",
    "InvestIAError",
    "LLMError",
    "LLMRateLimitError",
    "LLMTimeoutError",
    "ValidationError",
]
