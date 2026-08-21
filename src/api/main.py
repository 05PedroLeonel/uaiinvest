"""Aplicação FastAPI da uAIInvest.

Responsabilidades desta fábrica de app:
- CORS liberando o domínio do Lovable (`*.lovable.app`) e origens de produção.
- Middleware de `request_id`: gera um UUID por request, injeta no contexto do
  structlog (aparece em todo log) e devolve no header `X-Request-ID`.
- Exception handlers que mapeiam cada `InvestIAError` ao status HTTP correto.
- Registro das rotas (health, support placeholder, profile).
"""

from __future__ import annotations

import re
import uuid
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
from starlette.responses import Response
from structlog.contextvars import bind_contextvars, clear_contextvars

from src.api.routes import health, profile, support
from src.config import get_settings
from src.core.errors import DataIntegrityError, InvestIAError
from src.core.logging import get_logger, setup_logging

logger = get_logger(__name__)


def _constraint_name(exc: IntegrityError) -> str | None:
    """Nome da constraint violada, quando o driver expõe.

    No asyncpg o erro real fica em `exc.orig.__cause__`. É best-effort: se o
    driver não expuser, retorna None em vez de quebrar o handler.
    """
    cause = getattr(exc.orig, "__cause__", None)
    name = getattr(cause, "constraint_name", None)
    return name if isinstance(name, str) else None


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Ciclo de vida do app: configura logging na subida."""
    setup_logging()
    logger.info("app_startup", env=get_settings().env)
    yield
    logger.info("app_shutdown")


def _split_cors_origins() -> tuple[list[str], str | None]:
    """Separa origens literais das wildcard.

    `https://*.lovable.app` vira parte de um `allow_origin_regex`; origens sem
    `*` entram como `allow_origins` literais.
    """
    settings = get_settings()
    literal: list[str] = []
    wildcard_patterns: list[str] = []
    for origin in settings.allowed_origins:
        if "*" in origin:
            escaped = re.escape(origin).replace(r"\*", "[^.]+")
            wildcard_patterns.append(escaped)
        else:
            literal.append(origin)

    regex = "|".join(wildcard_patterns) if wildcard_patterns else None
    return literal, regex


def create_app() -> FastAPI:
    """Fábrica do app FastAPI."""
    app = FastAPI(
        title="uAIInvest Backend",
        version="0.1.0",
        summary="Copiloto de inteligência para traders — Agentes de Pesquisa e Atendimento",
        lifespan=lifespan,
    )

    cors_origins, cors_regex = _split_cors_origins()
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins,
        allow_origin_regex=cors_regex,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def request_id_middleware(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        """Gera/propaga um request_id e o injeta nos logs e na resposta."""
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        request.state.request_id = request_id
        bind_contextvars(request_id=request_id)
        try:
            response = await call_next(request)
        finally:
            clear_contextvars()
        response.headers["X-Request-ID"] = request_id
        return response

    @app.exception_handler(InvestIAError)
    async def investia_error_handler(request: Request, exc: InvestIAError) -> JSONResponse:
        """Mapeia erros de domínio ao status HTTP declarado na exceção."""
        request_id = getattr(request.state, "request_id", None)
        logger.warning(
            "domain_error",
            error=type(exc).__name__,
            http_status=exc.http_status,
            request_id=request_id,
        )
        return JSONResponse(
            status_code=exc.http_status,
            content={
                "error": type(exc).__name__,
                "detail": exc.message,
                "request_id": request_id,
            },
        )

    @app.exception_handler(IntegrityError)
    async def integrity_error_handler(request: Request, exc: IntegrityError) -> JSONResponse:
        """Converte violação de constraint do banco no envelope de erro padrão.

        Sem este handler o `IntegrityError` do SQLAlchemy escapa dos handlers e
        o cliente recebe um 500 em `text/plain`, sem `request_id` — quebrando o
        contrato de erro de docs/API_CONTRACT.md e deixando o incidente sem
        rastro correlacionável.

        O `detail` é genérico de propósito: a mensagem do driver carrega nomes
        de tabela e constraint, que não vão para o cliente. Esse detalhe fica
        no log, do lado do servidor.
        """
        request_id = getattr(request.state, "request_id", None)
        logger.warning(
            "integrity_error",
            constraint=_constraint_name(exc),
            request_id=request_id,
        )
        return JSONResponse(
            status_code=DataIntegrityError.http_status,
            content={
                "error": DataIntegrityError.__name__,
                "detail": (
                    "A operação viola uma restrição de integridade: referência "
                    "para registro inexistente ou valor duplicado."
                ),
                "request_id": request_id,
            },
        )

    app.include_router(health.router)
    app.include_router(support.router)
    app.include_router(profile.router)

    return app


app = create_app()
