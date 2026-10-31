# Atalhos do ambiente local no Windows. O passo a passo está no README.md.
.DEFAULT_GOAL := help
.PHONY: help setup env check-key up down ps logs migrate

POWERSHELL := powershell -NoProfile -ExecutionPolicy Bypass -File

help:
	@echo Comandos disponiveis:
	@echo   make setup      Gera o .env, sobe os servicos e cria as tabelas
	@echo   make env        Gera o .env sem sobrescrever um arquivo existente
	@echo   make check-key  Confere a chave da Anthropic que esta no .env
	@echo   make up         Sobe os servicos e espera ficarem saudaveis
	@echo   make migrate    Cria ou atualiza as tabelas do banco
	@echo   make ps         Mostra os servicos e o estado de cada um
	@echo   make logs       Acompanha os logs do backend
	@echo   make down       Desliga os servicos e mantem os dados

setup: env up migrate

env:
	@$(POWERSHELL) scripts/generate-env.ps1

check-key:
	@$(POWERSHELL) scripts/check-anthropic-key.ps1

up:
	docker compose up -d --build --wait

down:
	docker compose down

ps:
	docker compose ps

logs:
	docker compose logs -f app

migrate:
	docker compose exec app uv run alembic upgrade head
