"""Testes do Settings tipado (Seção 1 do CLAUDE.md)."""

from __future__ import annotations

import pytest
from pydantic import ValidationError as PydanticValidationError

from src.config.settings import Settings


def test_settings_loads_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
    monkeypatch.setenv("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/0")
    monkeypatch.setenv("NEWS_FEED_URLS", "https://a.com/rss, https://b.com/rss")

    settings = Settings(_env_file=None)  # type: ignore[call-arg]

    assert settings.anthropic_api_key == "k"
    # Lista separada por vírgula vira list[str], com trim.
    assert settings.news_feed_urls == ["https://a.com/rss", "https://b.com/rss"]


def test_allowed_origins_accepts_csv(monkeypatch: pytest.MonkeyPatch) -> None:
    """Regressão: `ALLOWED_ORIGINS` em CSV não pode estourar SettingsError.

    O pydantic-settings faz JSON-decode de campos `list[str]` dentro da própria
    settings source — antes do field_validator. Sem `NoDecode` no campo, um
    valor CSV quebra a inicialização do app (mesmo bug que `NEWS_FEED_URLS`).
    """
    monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
    monkeypatch.setenv("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/0")
    monkeypatch.setenv("ALLOWED_ORIGINS", "https://*.lovable.app, http://localhost:3000")

    settings = Settings(_env_file=None)  # type: ignore[call-arg]

    assert settings.allowed_origins == ["https://*.lovable.app", "http://localhost:3000"]


def test_settings_fails_without_required_var(monkeypatch: pytest.MonkeyPatch) -> None:
    # App não sobe com config inválida: falta a chave obrigatória.
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("REDIS_URL", raising=False)

    with pytest.raises(PydanticValidationError):
        Settings(_env_file=None)  # type: ignore[call-arg]


def test_is_production_flag(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
    monkeypatch.setenv("DATABASE_URL", "x")
    monkeypatch.setenv("REDIS_URL", "y")
    monkeypatch.setenv("ENV", "production")

    settings = Settings(_env_file=None)  # type: ignore[call-arg]

    assert settings.is_production is True
