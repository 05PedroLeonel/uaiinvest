"""Hierarquia de exceções customizadas da uAIInvest.

Regra inviolável (Seção 13.3 do CLAUDE.md): zero `Exception` genérico no
código. Todo erro esperado herda de `InvestIAError`. Erros de LLM (rate limit,
timeout) são tratados separadamente de erros de rede/API externa.

Cada exceção carrega um `http_status` sugerido — usado pelos exception handlers
do FastAPI para mapear o erro ao status HTTP correto (ver src/api/main.py).
"""

from __future__ import annotations


class InvestIAError(Exception):
    """Base de toda exceção esperada da uAIInvest.

    `message` é a mensagem legível; `http_status` é o status HTTP sugerido
    quando o erro atravessa a camada de API.
    """

    #: Status HTTP padrão para esta classe de erro.
    http_status: int = 500

    def __init__(self, message: str, *, http_status: int | None = None) -> None:
        super().__init__(message)
        self.message = message
        if http_status is not None:
            self.http_status = http_status


# --- Erros de LLM (Anthropic) --------------------------------------------


class LLMError(InvestIAError):
    """Falha genérica ao chamar a API do Claude que não é rede nem rate limit.

    Ex.: content filter, resposta malformada, erro inesperado do SDK.
    """

    http_status = 502


class LLMRateLimitError(LLMError):
    """A API do Claude retornou rate limit (429) após esgotar os retries."""

    http_status = 429


class LLMTimeoutError(LLMError):
    """A chamada à API do Claude excedeu o timeout após esgotar os retries."""

    http_status = 504


# --- Erros de dependências externas --------------------------------------


class ExternalAPIError(InvestIAError):
    """Falha ao chamar uma API externa que não seja o Claude.

    Ex.: BRApi (cotações), Voyage (embeddings), feeds de notícias.
    Nunca retornar dado fabricado nesses casos (Seção 14 — red lines).
    """

    http_status = 502


class DatabaseError(InvestIAError):
    """Falha na camada de persistência (Postgres/SQLAlchemy)."""

    http_status = 500


class DataIntegrityError(DatabaseError):
    """Violação de constraint do banco: FK para registro inexistente, unique...

    409 e não 500: na prática isso acontece quando o cliente referencia um
    recurso que não existe (ex.: `session_id` de uma sessão inexistente). É
    conflito com o estado atual dos dados, não falha do servidor — devolver
    500 faria o frontend tratar erro de input como indisponibilidade.
    """

    http_status = 409


class ValidationError(InvestIAError):
    """Dado de entrada inválido segundo as regras de negócio da uAIInvest.

    Distinta da `pydantic.ValidationError`: esta é para validações de domínio
    que o FastAPI/Pydantic não capturam automaticamente.
    """

    http_status = 422
