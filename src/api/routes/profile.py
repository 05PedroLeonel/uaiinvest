"""CRUD do perfil cadastrado (Seção 4 do CLAUDE.md).

Lembrete: o perfil NÃO é carteira. É apenas o que o usuário diz que acompanha
(tickers, setores, mercados, estilo) — contexto para os dois agentes.
"""

from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.schemas import ProfileInput, ProfileResponse
from src.core.errors import ValidationError
from src.core.logging import get_logger
from src.data.database import get_session
from src.data.models import UserProfile

logger = get_logger(__name__)

router = APIRouter(prefix="/api/v1/profile", tags=["profile"])


async def _get_profile(session: AsyncSession, user_id: uuid.UUID) -> UserProfile | None:
    """Busca o perfil de um usuário, ou None."""
    result = await session.execute(select(UserProfile).where(UserProfile.user_id == user_id))
    return result.scalar_one_or_none()


@router.get("/{user_id}", response_model=ProfileResponse)
async def get_profile(
    user_id: uuid.UUID,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> UserProfile:
    """Retorna o perfil cadastrado do usuário. 404 se não existir."""
    profile = await _get_profile(session, user_id)
    if profile is None:
        raise ValidationError("Perfil não encontrado para este usuário", http_status=404)
    return profile


@router.put("/{user_id}", response_model=ProfileResponse)
async def upsert_profile(
    user_id: uuid.UUID,
    payload: ProfileInput,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> UserProfile:
    """Cria ou atualiza o perfil cadastrado do usuário."""
    profile = await _get_profile(session, user_id)
    if profile is None:
        profile = UserProfile(user_id=user_id)
        session.add(profile)

    profile.tickers = payload.tickers
    profile.sectors = payload.sectors
    profile.markets = payload.markets
    profile.style = payload.style

    await session.commit()
    await session.refresh(profile)

    logger.info("profile_upserted", user_id=str(user_id))
    return profile
