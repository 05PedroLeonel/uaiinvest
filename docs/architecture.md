# Arquitetura — uAIInvest Backend

Documento vivo. Descreve o fluxo dos dois agentes e como os módulos se
encaixam. Detalhes de produto: `CLAUDE.md` (fonte da verdade).

## Visão geral dos dois agentes

```
                    ┌─────────────────────────────────────────────┐
                    │            PERFIL CADASTRADO                 │
                    │  tickers · setores · mercados · estilo       │
                    │  (NÃO é carteira — Seção 4 do CLAUDE.md)     │
                    └───────────────┬─────────────────────────────┘
                                    │ (contexto compartilhado)
              ┌─────────────────────┴──────────────────────┐
              ▼                                             ▼
┌───────────────────────────┐               ┌───────────────────────────┐
│   AGENTE DE PESQUISA       │               │   AGENTE DE ATENDIMENTO   │
│   (proativo, Fase 3)       │               │   (reativo, Fase 2)       │
│                            │               │                           │
│  1. Detecção (RSS)         │               │  Detecta modo (Haiku):    │
│  2. Dedup semântica        │   cards       │   A = dúvidas             │
│     (Voyage + pgvector)    │  ─────────►   │   B = possíveis reações   │
│  3. Triagem (Haiku)        │  contexto     │                           │
│  4. Análise (Sonnet)       │               │  Responde (Sonnet, SSE)   │
│  5. Entrega (WebSocket)    │               │  Tool use: cotação (BRApi)│
└──────────────┬─────────────┘               └──────────────┬────────────┘
               │  ResearchCard                               │  ChatMessage
               ▼                                             ▼
        ┌──────────────────────── PostgreSQL 16 + pgvector ─────────────┐
        │  users · user_profiles · chat_sessions · chat_messages        │
        │  research_cards · llm_call_logs · news_items(embedding)       │
        └───────────────────────────────────────────────────────────────┘
                                   ▲
                                   │  cache · rate-limit · pub/sub cards
                              Redis 7
```

## Camadas de código (`src/`)

| Módulo | Responsabilidade |
|---|---|
| `config/` | `Settings` tipado (pydantic-settings). App não sobe com config inválida. |
| `core/` | Erros customizados (`InvestIAError` e subclasses), logging estruturado. |
| `llm/` | **Único** módulo que conhece IDs de modelo. Wrapper Anthropic, custos, retry, call log. |
| `data/` | Engine async SQLAlchemy, sessão, cache Redis, modelos ORM. |
| `api/` | App FastAPI, middleware `request_id`, exception handlers, rotas REST (+ SSE/WS nas próximas fases). |
| `integrations/` | Clientes externos (BRApi, Voyage, feeds) atrás de interfaces. *(Fases 2–3)* |
| `agents/` | Lógica dos agentes de Pesquisa e Atendimento. *(Fases 2–3)* |
| `jobs/` | Scheduler (APScheduler) do pipeline de Pesquisa. *(Fase 3)* |

## Fluxo de request (Fase 1)

```
HTTP request
   │
   ├─ request_id middleware  → gera UUID, injeta no structlog, header X-Request-ID
   ├─ CORS                    → libera *.lovable.app
   ├─ rota (health/profile/support)
   │     └─ Depends(get_session)  → sessão async por request
   │     └─ Depends(get_redis)    → cliente Redis singleton
   └─ exception handler       → InvestIAError → status HTTP correto + corpo JSON
```

## Instrumentação de custo

Toda chamada ao Claude passa por `src/llm/client.py`, que calcula o custo
(`calculate_cost`) e produz um `LLMCallLogEntry`. A persistência em
`llm_call_logs` acumula custo por usuário e por agente (Seção 11 do CLAUDE.md).

## Decisões de portabilidade de tipos

Os modelos usam tipos nativos do Postgres (ARRAY, JSONB, `pgvector.Vector`)
com `with_variant(JSON, "sqlite")`, e `Uuid` genérico. Assim os testes rodam em
SQLite async sem Postgres, enquanto produção usa os tipos nativos.
```
