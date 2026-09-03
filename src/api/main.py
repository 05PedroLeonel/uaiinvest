"""Aplicação FastAPI da uAIInvest.

Responsabilidades desta fábrica de app:
- CORS liberando o domínio do Lovable (`*.lovable.app`) e origens de produção.
- Middleware de `request_id`: gera um UUID por request, injeta no contexto do
  structlog (aparece em todo log) e devolve no header `X-Request-ID`.
- Exception handlers que colocam TODA resposta de erro no mesmo envelope
  (`error`, `detail`, `request_id`): erros de domínio (`InvestIAError`),
  violação de constraint (`IntegrityError`), validação de schema
  (`RequestValidationError`, que ainda acrescenta `fields`) e as
  `HTTPException` do Starlette (404 de rota, 405).
- Registro das rotas (health, support placeholder, profile).
"""

from __future__ import annotations

import re
import uuid
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from http import HTTPStatus

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.responses import Response
from structlog.contextvars import bind_contextvars, clear_contextvars

from src.api.routes import health, profile, support
from src.config import get_settings
from src.core.errors import DataIntegrityError, InvestIAError, ValidationError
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


def _field_errors(exc: RequestValidationError) -> list[dict[str, str]]:
    """Normaliza os erros do Pydantic para o envelope da API.

    Mantém apenas o caminho do campo e a mensagem. As chaves `input` e `ctx`
    do Pydantic são descartadas de propósito: `input` devolve o valor que o
    usuário enviou — para `message`, até 8000 caracteres de conversa — e o
    corpo do erro acabaria replicando conteúdo do usuário para o frontend
    (Seção 13.2 do CLAUDE.md).
    """
    normalized: list[dict[str, str]] = []
    for error in exc.errors():
        location = ".".join(str(part) for part in error.get("loc", ()))
        normalized.append({"field": location, "message": str(error.get("msg", ""))})
    return normalized


def _short_field_names(field_errors: list[dict[str, str]]) -> list[str]:
    """Últimos segmentos dos caminhos, sem repetir, para a mensagem e o log.

    `body.session_id` vira `session_id`. Usado no `detail` legível e no log —
    onde entram apenas nomes de campo, nunca valores.
    """
    names: list[str] = []
    for error in field_errors:
        name = error["field"].rsplit(".", 1)[-1] or error["field"]
        if name and name not in names:
            names.append(name)
    return names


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

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        """Converte o 422 do Pydantic no envelope de erro padrão.

        Sem este handler o FastAPI responde no formato nativo
        (`{"detail": [{...}]}`), que diverge do envelope documentado em
        docs/API_CONTRACT.md e obrigaria o frontend a tratar dois formatos.

        O corpo nativo ainda inclui `input` — o valor que o usuário enviou.
        Numa `message` acima do limite isso devolveria a conversa inteira ao
        cliente; `_field_errors` descarta essa chave.
        """
        request_id = getattr(request.state, "request_id", None)
        field_errors = _field_errors(exc)
        names = _short_field_names(field_errors)
        logger.warning(
            "request_validation_error",
            # Só nomes de campo — nunca os valores enviados.
            fields=names,
            request_id=request_id,
        )
        detail = (
            f"Campos inválidos: {', '.join(names)}." if names else "Corpo da requisição inválido."
        )
        return JSONResponse(
            status_code=ValidationError.http_status,
            content={
                "error": ValidationError.__name__,
                "detail": detail,
                "request_id": request_id,
                "fields": field_errors,
            },
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        """Coloca 404 de rota, 405 e demais `HTTPException` no envelope.

        O default do Starlette responde `{"detail": "Not Found"}`, sem
        `error` nem `request_id`. `error` vem da fase do status HTTP, sem
        espaços (404 → `NotFound`, 405 → `MethodNotAllowed`), para o frontend
        poder discriminar sem parsear texto.

        Os headers da exceção são preservados: `405` traz `Allow`, e perdê-lo
        quebraria clientes que dependem dele.
        """
        request_id = getattr(request.state, "request_id", None)
        try:
            error_name = HTTPStatus(exc.status_code).phrase.replace(" ", "")
        except ValueError:
            # Status fora da enum (ex.: código customizado): não quebra o handler.
            error_name = "HTTPError"
        logger.warning(
            "http_error",
            error=error_name,
            http_status=exc.status_code,
            request_id=request_id,
        )
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": error_name,
                "detail": str(exc.detail),
                "request_id": request_id,
            },
            headers=exc.headers,
        )

    app.include_router(health.router)
    app.include_router(support.router)
    app.include_router(profile.router)

    return app


app = create_app()
