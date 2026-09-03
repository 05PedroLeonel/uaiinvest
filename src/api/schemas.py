"""Schemas Pydantic de request/response da API (contrato com o Lovable).

Mantidos separados dos modelos ORM: a API expõe estes schemas, não as
entidades do banco. Ver docs/API_CONTRACT.md.
"""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from src.data.models import OperationStyle

# --- Health ---------------------------------------------------------------


class HealthResponse(BaseModel):
    """Resposta do endpoint de saúde."""

    status: str
    db: str
    redis: str


# --- Support (placeholder da Fase 1) --------------------------------------


class SupportChatRequest(BaseModel):
    """Corpo da requisição ao Atendimento (placeholder da Fase 1)."""

    session_id: uuid.UUID
    message: str = Field(min_length=1, max_length=8000)


class SupportChatResponse(BaseModel):
    """Resposta do placeholder do Atendimento. SSE real chega na Fase 2."""

    response: str
    mode: str | None = None


# --- Profile (perfil cadastrado — NÃO é carteira) -------------------------


class ProfileInput(BaseModel):
    """Dados que o usuário cadastra sobre o que acompanha (Seção 4)."""

    tickers: list[str] = Field(default_factory=list)
    sectors: list[str] = Field(default_factory=list)
    markets: list[str] = Field(default_factory=list)
    style: OperationStyle | None = None


class ProfileResponse(BaseModel):
    """Perfil cadastrado retornado pela API."""

    model_config = ConfigDict(from_attributes=True)

    user_id: uuid.UUID
    tickers: list[str]
    sectors: list[str]
    markets: list[str]
    style: OperationStyle | None
    created_at: datetime
    updated_at: datetime


# --- Erros ----------------------------------------------------------------


class FieldError(BaseModel):
    """Um campo que falhou na validação de schema.

    Carrega apenas o caminho do campo e o motivo. O valor enviado pelo
    usuário NUNCA entra aqui: `message` pode ter até 8000 caracteres de
    conversa, e devolvê-la no corpo do erro a exporia ao log do frontend
    (Seção 13.2 do CLAUDE.md).
    """

    field: str
    message: str


class ErrorResponse(BaseModel):
    """Corpo padrão de erro retornado pelos exception handlers."""

    error: str
    detail: str
    request_id: str | None = None
    #: Preenchido só em 422 de validação de schema; ausente nos demais erros.
    fields: list[FieldError] | None = None
