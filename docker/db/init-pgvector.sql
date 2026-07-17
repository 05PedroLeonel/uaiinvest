-- Habilita a extensão pgvector no banco da uAIInvest.
-- Executado automaticamente pelo Postgres na primeira inicialização
-- (docker-entrypoint-initdb.d). A migration inicial do Alembic também
-- roda "CREATE EXTENSION IF NOT EXISTS vector" para ambientes fora do compose.
CREATE EXTENSION IF NOT EXISTS vector;
