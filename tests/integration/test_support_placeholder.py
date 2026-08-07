"""Teste de integração do placeholder do Atendimento (Fase 1).

Verifica que o endpoint ecoa a mensagem e grava um `ChatMessage` no banco.
"""

from __future__ import annotations

import uuid

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.data.models import ChatMessage, ChatSession, MessageRole, User


@pytest.mark.asyncio
async def test_support_placeholder_echoes_and_persists(
    app_client: AsyncClient,
    session_factory: async_sessionmaker[AsyncSession],
) -> None:
    # Arranjo: cria usuário + sessão de chat.
    #
    # Os dois commits são intencionais e NÃO podem virar um só: não há
    # `relationship()` declarado entre `User` e `ChatSession`, então o
    # SQLAlchemy não conhece a dependência entre os mappers e pode emitir o
    # INSERT de `chat_sessions` antes do de `users` — violando a FK. Enquanto
    # o relacionamento não existir no modelo, o usuário precisa estar
    # persistido antes da sessão.
    user_id = uuid.uuid4()
    session_id = uuid.uuid4()
    async with session_factory() as session:
        session.add(User(id=user_id, email=f"{user_id}@test.dev"))
        await session.commit()

        session.add(ChatSession(id=session_id, user_id=user_id))
        await session.commit()

    # Ação: envia mensagem ao placeholder.
    resp = await app_client.post(
        "/api/v1/support/chat",
        json={"session_id": str(session_id), "message": "O que é dividend yield?"},
    )

    # Eco correto, modo nulo (SSE/detecção só na Fase 2).
    assert resp.status_code == 200
    assert resp.json() == {"response": "eco: O que é dividend yield?", "mode": None}

    # Persistência: uma ChatMessage do usuário gravada.
    async with session_factory() as session:
        result = await session.execute(
            select(ChatMessage).where(ChatMessage.session_id == session_id)
        )
        messages = result.scalars().all()

    assert len(messages) == 1
    assert messages[0].role == MessageRole.USER
    assert messages[0].content == "O que é dividend yield?"
    assert messages[0].mode is None
