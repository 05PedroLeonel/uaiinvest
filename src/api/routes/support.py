"""Endpoint do Agente de Atendimento — PLACEHOLDER da Fase 1.

Nesta fase o endpoint apenas ecoa a mensagem e a grava como `ChatMessage`.
O streaming SSE real, a detecção de modo (A/B) e o tool use chegam na Fase 2
(ver docs/API_CONTRACT.md, seção "Atendimento").
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.schemas import SupportChatRequest, SupportChatResponse
from src.core.logging import get_logger
from src.data.database import get_session
from src.data.models import ChatMessage, MessageRole

logger = get_logger(__name__)

router = APIRouter(prefix="/api/v1/support", tags=["support"])


@router.post("/chat", response_model=SupportChatResponse)
async def chat(
    payload: SupportChatRequest,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> SupportChatResponse:
    """Placeholder: grava a mensagem do usuário e devolve um eco.

    NÃO loga o conteúdo da mensagem (Seção 13.2 do CLAUDE.md).
    """
    user_message = ChatMessage(
        session_id=payload.session_id,
        role=MessageRole.USER,
        content=payload.message,
        mode=None,
    )
    session.add(user_message)
    await session.commit()

    logger.info("support_placeholder_message_saved", session_id=str(payload.session_id))
    return SupportChatResponse(response=f"eco: {payload.message}", mode=None)
