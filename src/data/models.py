"""Modelos ORM (SQLAlchemy 2.0) da uAIInvest.

Tipos específicos do Postgres (ARRAY, JSONB, pgvector) usam `with_variant`
para degradar para JSON no SQLite — assim os testes rodam em SQLite async e a
produção usa os tipos nativos do Postgres. UUID usa o tipo `Uuid` genérico do
SQLAlchemy 2.0, portátil entre backends.

IMPORTANTE (Seção 4 do CLAUDE.md): `UserProfile` NÃO é uma carteira. Não
representa dinheiro nem conexão com corretora. É apenas o que o usuário diz
que acompanha — contexto de personalização para os dois agentes.
"""

from __future__ import annotations

import enum
import uuid
from datetime import datetime, timezone

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    JSON,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    Uuid,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
)


def _utcnow() -> datetime:
    """Timestamp timezone-aware em UTC (default das colunas de data)."""
    return datetime.now(timezone.utc)


def _enum_values(enum_cls: type[enum.Enum]) -> list[str]:
    """values_callable: persiste o VALOR do enum (não o nome).

    Sem isto, o SQLAlchemy grava o nome do membro (DAY_TRADE) em vez do valor
    (day_trade), divergindo da migration e do contrato de API.
    """
    return [str(member.value) for member in enum_cls]


# Tipos portáteis: nativos no Postgres, JSON no SQLite (testes).
_TextArray = ARRAY(Text()).with_variant(JSON(), "sqlite")
_JsonB = JSONB().with_variant(JSON(), "sqlite")
_Embedding = Vector(1024).with_variant(JSON(), "sqlite")


class Base(DeclarativeBase):
    """Base declarativa de todos os modelos."""


class OperationStyle(str, enum.Enum):
    """Estilo de operação do usuário (perfil cadastrado)."""

    DAY_TRADE = "day_trade"
    SWING = "swing"
    POSITION = "position"


class MessageRole(str, enum.Enum):
    """Papel de uma mensagem no chat do Atendimento."""

    USER = "user"
    ASSISTANT = "assistant"


class User(Base):
    """Usuário da plataforma."""

    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )

    profile: Mapped[UserProfile | None] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )


class UserProfile(Base):
    """Perfil cadastrado — o que o usuário acompanha (NÃO é carteira real).

    Contexto de personalização compartilhado pelos dois agentes (Seção 4).
    """

    __tablename__ = "user_profiles"

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    tickers: Mapped[list[str]] = mapped_column(_TextArray, default=list, nullable=False)
    sectors: Mapped[list[str]] = mapped_column(_TextArray, default=list, nullable=False)
    markets: Mapped[list[str]] = mapped_column(_TextArray, default=list, nullable=False)
    style: Mapped[OperationStyle | None] = mapped_column(
        Enum(OperationStyle, native_enum=False, length=16, values_callable=_enum_values),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False
    )

    user: Mapped[User] = relationship(back_populates="profile")


class ChatSession(Base):
    """Sessão de conversa do Agente de Atendimento."""

    __tablename__ = "chat_sessions"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )

    messages: Mapped[list[ChatMessage]] = relationship(
        back_populates="session", cascade="all, delete-orphan"
    )


class ChatMessage(Base):
    """Mensagem individual de uma sessão de chat.

    `mode` é 'A', 'B' ou null (só se aplica a respostas do Atendimento).
    """

    __tablename__ = "chat_messages"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("chat_sessions.id", ondelete="CASCADE"), index=True
    )
    role: Mapped[MessageRole] = mapped_column(
        Enum(MessageRole, native_enum=False, length=16, values_callable=_enum_values),
        nullable=False,
    )
    content: Mapped[str] = mapped_column(Text(), nullable=False)
    mode: Mapped[str | None] = mapped_column(String(1), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )

    session: Mapped[ChatSession] = relationship(back_populates="messages")


class ResearchCard(Base):
    """Card gerado pelo Agente de Pesquisa (Seção 6.1 do CLAUDE.md)."""

    __tablename__ = "research_cards"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    headline: Mapped[str] = mapped_column(Text(), nullable=False)
    source_url: Mapped[str] = mapped_column(Text(), nullable=False)
    affected_markets: Mapped[dict[str, str | None]] = mapped_column(_JsonB, nullable=False)
    direction: Mapped[dict[str, str | None]] = mapped_column(_JsonB, nullable=False)
    confidence: Mapped[int] = mapped_column(Integer(), nullable=False)
    contextual_reading: Mapped[str] = mapped_column(Text(), nullable=False)
    alternative_scenarios: Mapped[list[str]] = mapped_column(_JsonB, default=list, nullable=False)
    affected_tickers: Mapped[list[str]] = mapped_column(_TextArray, default=list, nullable=False)
    raw_news_url: Mapped[str | None] = mapped_column(Text(), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False, index=True
    )


class LLMCallLog(Base):
    """Registro persistido de cada chamada à API do Claude (Seção 11)."""

    __tablename__ = "llm_call_logs"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    agent: Mapped[str] = mapped_column(String(16), nullable=False)
    model: Mapped[str] = mapped_column(String(64), nullable=False)
    tokens_in: Mapped[int] = mapped_column(Integer(), default=0, nullable=False)
    tokens_out: Mapped[int] = mapped_column(Integer(), default=0, nullable=False)
    cache_write_tokens: Mapped[int] = mapped_column(Integer(), default=0, nullable=False)
    cache_read_tokens: Mapped[int] = mapped_column(Integer(), default=0, nullable=False)
    latency_ms: Mapped[int] = mapped_column(Integer(), default=0, nullable=False)
    cost_usd: Mapped[float] = mapped_column(Float(), default=0.0, nullable=False)
    request_id: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False, index=True
    )


class NewsItem(Base):
    """Notícia captada pelo pipeline de Pesquisa (dedup semântica — Fase 3).

    `embedding` é vetor de 1024 dimensões (Voyage voyage-3) no Postgres; no
    SQLite dos testes degrada para JSON.
    """

    __tablename__ = "news_items"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_url: Mapped[str] = mapped_column(Text(), nullable=False)
    title: Mapped[str] = mapped_column(Text(), nullable=False)
    content_hash: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    embedding: Mapped[list[float] | None] = mapped_column(_Embedding, nullable=True)
    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    is_duplicate: Mapped[bool] = mapped_column(default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )
