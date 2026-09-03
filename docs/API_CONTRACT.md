# API Contract — uAIInvest Backend

> Contrato entre o backend (este repositório) e o frontend (Lovable).
> Base URL (dev): `http://localhost:8000`
> Versão atual dos endpoints estáveis: `v1`.

Todas as respostas são JSON (exceto SSE e WebSocket). Todo request recebe um
header `X-Request-ID` na resposta — repasse-o em requisições subsequentes para
correlação de logs.

## Convenção de erros

Erros de domínio retornam o corpo:

```json
{ "error": "NomeDaExcecao", "detail": "mensagem legível", "request_id": "uuid" }
```

| Exceção | HTTP |
|---|---|
| `ValidationError` | 422 (ou 404 quando recurso não existe) |
| `DataIntegrityError` | 409 |
| `LLMRateLimitError` | 429 |
| `LLMTimeoutError` | 504 |
| `LLMError` / `ExternalAPIError` | 502 |
| `DatabaseError` | 500 |

`DataIntegrityError` (409) sai quando o request referencia um registro que não
existe ou colide com um valor único — por exemplo, `POST /support/chat` com um
`session_id` sem sessão correspondente, ou `PUT /profile/{user_id}` para um
usuário não cadastrado. É erro de input, não indisponibilidade: **não faz
sentido o frontend fazer retry**. O `detail` é genérico de propósito; nomes de
tabela e constraint ficam só no log do servidor.

### 422 — validação de schema

Quando o corpo não bate com o schema, o 422 traz um campo extra `fields`, com
um item por campo rejeitado:

```json
{
  "error": "ValidationError",
  "detail": "Campos inválidos: session_id, message.",
  "request_id": "uuid",
  "fields": [
    { "field": "body.session_id", "message": "Input should be a valid UUID" },
    { "field": "body.message", "message": "String should have at least 1 character" }
  ]
}
```

`field` é o caminho completo (`body.session_id`) — use-o para destacar o campo
no formulário. **O valor enviado nunca volta na resposta:** a chave `input` do
formato nativo do Pydantic é descartada, porque `message` aceita até 8000
caracteres de conversa e o corpo do erro replicaria conteúdo do usuário.

`fields` só aparece em 422 de schema. Nos demais erros ele vem ausente ou
`null`.

### Erros de rota

404 de rota inexistente e 405 de método não permitido usam o **mesmo
envelope**, com `error` derivado do status: `NotFound`, `MethodNotAllowed`.
O 405 preserva o header `Allow`.

```json
{ "error": "NotFound", "detail": "Not Found", "request_id": "uuid" }
```

> Em resumo: **toda** resposta de erro desta API é JSON com `error`, `detail` e
> `request_id`. O frontend não precisa tratar nenhum formato alternativo.

---

## Fase 1 — endpoints implementados

### `GET /health`

Verifica banco e Redis.

**200** (tudo ok) / **503** (algo degradado):

```json
{ "status": "ok", "db": "ok", "redis": "ok" }
```

---

### `GET /api/v1/profile/{user_id}`

Retorna o perfil cadastrado (o que o usuário acompanha — **não é carteira**).

**200:**

```json
{
  "user_id": "b1c1...",
  "tickers": ["PETR4", "VALE3"],
  "sectors": ["commodities"],
  "markets": ["bolsa", "cambio"],
  "style": "swing",
  "created_at": "2026-07-17T12:00:00Z",
  "updated_at": "2026-07-17T12:00:00Z"
}
```

**404** se o perfil não existir.

### `PUT /api/v1/profile/{user_id}`

Cria ou atualiza o perfil cadastrado.

**Request:**

```json
{
  "tickers": ["PETR4", "VALE3"],
  "sectors": ["commodities"],
  "markets": ["bolsa", "cambio"],
  "style": "swing"
}
```

`style` ∈ `day_trade` | `swing` | `position` | `null`. Todos os campos são
opcionais (default: listas vazias / `null`).

**200:** mesmo shape do GET.

---

### `POST /api/v1/support/chat` — PLACEHOLDER (Fase 1)

Na Fase 1 apenas ecoa a mensagem e a grava como `ChatMessage`.
**Na Fase 2 este endpoint passa a responder via SSE** (ver abaixo).

**Request:**

```json
{ "session_id": "uuid-da-sessao", "message": "O que é dividend yield?" }
```

**200:**

```json
{ "response": "eco: O que é dividend yield?", "mode": null }
```

---

## Fases seguintes — esqueleto do contrato (ainda não implementado)

### `POST /api/v1/support/chat` (SSE) — Fase 2

Passa a retornar `text/event-stream`. Fluxo: detecta modo (A/B) → monta
contexto (perfil + últimos cards) → streama a resposta do Sonnet.

Formato dos eventos:

```
data: {"chunk": "texto parcial", "done": false}

data: {"chunk": "", "done": true, "mode": "A"}
```

### `WS /api/v1/research/ws/{user_id}` — Fase 3

WebSocket que mantém conexão aberta e faz push de cada `ResearchCard` novo do
usuário, serializado como JSON (estrutura na Seção 6.1 do CLAUDE.md):

```json
{
  "id": "uuid",
  "headline": "...",
  "source_url": "...",
  "affected_markets": { "bolsa": "positivo", "dolar": "negativo", "...": null },
  "direction": { "...": "..." },
  "confidence": 72,
  "contextual_reading": "...",
  "alternative_scenarios": ["...", "..."],
  "affected_tickers": ["PETR4"],
  "created_at": "2026-07-17T12:00:00Z"
}
```

Latência alvo: card salvo no banco → cliente recebe em < 5s.

---

## CORS

Liberado para `*.lovable.app` (dev) e origens de produção (variável
`ALLOWED_ORIGINS`, separada por vírgula).
