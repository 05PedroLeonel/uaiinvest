"""Configuração tipada da aplicação.

Lê variáveis de ambiente (ou `.env`) via `pydantic-settings`. A validação
acontece na instanciação: se uma variável obrigatória faltar ou estiver
malformada, o app não sobe — falha cedo, com mensagem clara (Seção 1 do
CLAUDE.md: "app não sobe com config inválida").

O acesso é sempre via `get_settings()`, que é um singleton com `lru_cache`.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Annotated, Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    """Configuração da uAIInvest carregada do ambiente.

    Todos os campos são tipados. Campos sem default são obrigatórios — a
    ausência deles impede a inicialização do app.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- Anthropic (obrigatório desde a Fase 1) ---
    anthropic_api_key: str = Field(..., alias="ANTHROPIC_API_KEY")

    # --- Voyage AI (usado a partir da Fase 3) ---
    voyage_api_key: str = Field(default="", alias="VOYAGE_API_KEY")

    # --- BRApi (usado a partir da Fase 2) ---
    brapi_token: str = Field(default="", alias="BRAPI_TOKEN")

    # --- Provedores de notícias (Fase 3) ---
    # Lista separada por vírgula no ambiente; exposta como list[str].
    # `NoDecode` é obrigatório: sem ele o pydantic-settings tenta fazer
    # JSON-decode do valor DENTRO da settings source, antes de qualquer
    # field_validator rodar — e `NEWS_FEED_URLS=a,b` estoura com SettingsError.
    news_feed_urls: Annotated[list[str], NoDecode] = Field(
        default_factory=list, alias="NEWS_FEED_URLS"
    )

    # --- Infraestrutura ---
    database_url: str = Field(..., alias="DATABASE_URL")
    redis_url: str = Field(..., alias="REDIS_URL")

    # --- App ---
    debug: bool = Field(default=True, alias="DEBUG")
    env: Literal["development", "test", "staging", "production"] = Field(
        default="development", alias="ENV"
    )
    # Origens liberadas no CORS, separadas por vírgula (mesmo motivo do
    # `NoDecode` acima).
    allowed_origins: Annotated[list[str], NoDecode] = Field(
        default_factory=lambda: ["https://*.lovable.app"], alias="ALLOWED_ORIGINS"
    )

    @field_validator("news_feed_urls", "allowed_origins", mode="before")
    @classmethod
    def _split_comma_separated(cls, value: object) -> object:
        """Aceita uma string separada por vírgula (formato .env) ou uma lista.

        `FOO=a,b,c` no ambiente vira `["a", "b", "c"]`. Vazio vira lista vazia.
        """
        if isinstance(value, str):
            return [item.strip() for item in value.split(",") if item.strip()]
        return value

    @property
    def is_production(self) -> bool:
        """True quando rodando em produção (JSON logging, sem debug)."""
        return self.env == "production"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Retorna a instância única de `Settings` (singleton via lru_cache).

    Usado como dependency no FastAPI e importado onde config for necessária.
    """
    # Sem `type: ignore`: o plugin do pydantic reconhece BaseSettings e não
    # exige os campos no __init__ — eles vêm do ambiente.
    return Settings()
