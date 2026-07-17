# Dockerfile de desenvolvimento (Fase 1).
# Usa uv para instalar dependências e uvicorn com --reload (hot reload).
# O Dockerfile de produção (multi-stage, sem reload, non-root) vem na Fase 4.
FROM python:3.12-slim

# uv oficial via imagem distroless (copia o binário estático).
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_COMPILE_BYTECODE=1

WORKDIR /app

# Instala dependências primeiro (camada cacheável) usando apenas os manifests.
COPY pyproject.toml uv.lock* ./
RUN uv sync --frozen --no-install-project || uv sync --no-install-project

# Copia o restante do projeto.
COPY . .
RUN uv sync --frozen || uv sync

EXPOSE 8000

CMD ["uv", "run", "uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
