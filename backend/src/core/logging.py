"""Setup de logging estruturado com `structlog`.

- Produção (`DEBUG=false`): JSON estruturado, queryável.
- Desenvolvimento (`DEBUG=true`): console colorido e legível.

Regras (Seção 13.2 do CLAUDE.md):
- NUNCA logar: conteúdo de mensagem do usuário, dados pessoais, chave de API,
  perfil completo.
- SEMPRE logar: request_id, latência, modelo usado, tokens in/out, custo USD,
  função chamada.

O `request_id` é injetado por request via contextvars (ver o middleware em
src/api/main.py) e aparece automaticamente em toda linha de log.
"""

from __future__ import annotations

import logging
import sys
from typing import Any

import structlog
from structlog.contextvars import merge_contextvars

from src.config import get_settings


def setup_logging() -> None:
    """Configura o structlog uma vez, na inicialização do app.

    Idempotente: chamar mais de uma vez apenas reconfigura com o mesmo estado.
    """
    settings = get_settings()

    shared_processors: list[Any] = [
        merge_contextvars,  # injeta request_id e afins do contexto
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        structlog.processors.StackInfoRenderer(),
    ]

    if settings.debug:
        # Dev: bonito no console.
        renderer: Any = structlog.dev.ConsoleRenderer(colors=True)
    else:
        # Produção: JSON, uma linha por evento, fácil de indexar.
        shared_processors.append(structlog.processors.format_exc_info)
        renderer = structlog.processors.JSONRenderer()

    structlog.configure(
        processors=[*shared_processors, renderer],
        wrapper_class=structlog.make_filtering_bound_logger(
            logging.DEBUG if settings.debug else logging.INFO
        ),
        logger_factory=structlog.PrintLoggerFactory(file=sys.stdout),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str | None = None) -> structlog.stdlib.BoundLogger:
    """Retorna um logger estruturado.

    `name` costuma ser `__name__` do módulo chamador.
    """
    return structlog.get_logger(name)  # type: ignore[no-any-return]
