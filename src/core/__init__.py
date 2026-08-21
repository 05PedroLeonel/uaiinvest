"""Núcleo compartilhado: erros customizados, logging, tipos comuns."""

from src.core.errors import (
    DatabaseError,
    DataIntegrityError,
    ExternalAPIError,
    InvestIAError,
    LLMError,
    LLMRateLimitError,
    LLMTimeoutError,
    ValidationError,
)

__all__ = [
    "DataIntegrityError",
    "DatabaseError",
    "ExternalAPIError",
    "InvestIAError",
    "LLMError",
    "LLMRateLimitError",
    "LLMTimeoutError",
    "ValidationError",
]
