```markdown
# CLAUDE.md — Axion

Este arquivo orienta o Claude Code (e qualquer outro agente de IA) sobre como trabalhar no monorepo da Axion. Também serve como documento guarda-chuva da empresa: padrões, decisões técnicas e convenções que valem pra todos os projetos.

Sempre leia este arquivo na íntegra antes de começar uma tarefa.

---

## 1. Sobre a Axion

Axion é uma empresa brasileira que constrói **agentes de IA e automações sob medida** para clientes empresariais. Hoje, dois produtos principais:

1. **Atendimento WhatsApp** — agente conversacional humanizado integrado ao WhatsApp para atendimento ao cliente.
2. **Consulta de contratos imobiliários** — agente RAG que responde perguntas sobre contratos de imobiliárias a partir dos documentos digitalizados.

A equipe técnica é pequena (2 pessoas). **O Claude Code é parte do time** — ele escreve a maior parte do código, faz pares com os devs e mantém a documentação. Otimize sempre pra simplicidade, clareza e manutenibilidade por uma equipe enxuta.

---

## 2. Stack oficial

Estas são decisões já tomadas. Não mude sem discutir com o time.

| Camada | Escolha | Por quê |
|---|---|---|
| Linguagem | **Python 3.11+** | Ecossistema de IA mais maduro |
| Framework web | **FastAPI** | Async, tipado, ótimo com Pydantic |
| Validação/tipos | **Pydantic v2** | Padrão Python moderno |
| LLM | **Claude (Anthropic)** | Padrão da casa |
| SDK | `anthropic` (Python) | Oficial |
| Orquestração de agents | **LangGraph** quando há múltiplos passos/decisões; **SDK puro** pra fluxos lineares | Ver seção 6 |
| RAG | **LlamaIndex** | Mais focado em RAG que LangChain |
| Vector DB | **Qdrant** (Cloud free tier no início, self-hosted depois) | Open-source, ótimo Python SDK |
| Embeddings | **voyage-3** (Voyage AI) | Recomendação oficial da Anthropic |
| Banco relacional | **Postgres** (Cloud SQL) | Padrão |
| Storage | **Google Cloud Storage** | PDFs, anexos, mídia |
| Cache/filas | **Redis** (Memorystore quando necessário) | — |
| WhatsApp | **Evolution API** (MVP) → **Meta Cloud API** (produção/escala) | Ver seção 7 |
| Cloud | **Google Cloud Platform** | Multi-project por cliente |
| Compute | **Cloud Run** | Serverless, paga por uso |
| Gerenciador de pacotes | **uv** | Mais rápido que pip/poetry |
| Lint/format | **ruff** + **black** | Padrão Python moderno |
| Testes | **pytest** + **pytest-asyncio** | — |
| Type check | **mypy** (modo strict) | — |
| CI/CD | **GitHub Actions** + **Cloud Build** | Por enquanto deploy manual com gate |

---

## 3. Estrutura do monorepo

```
axion/
├── CLAUDE.md                   ← este arquivo
├── README.md
├── pyproject.toml              ← dependências e config raiz
├── uv.lock
├── .python-version
├── .gitignore
├── .env.example                ← nunca commitar .env
│
├── packages/                   ← código compartilhado
│   ├── core/                   ← prompts, modelos Pydantic, utils
│   │   ├── pyproject.toml
│   │   └── src/axion_core/
│   │       ├── prompts/        ← prompts versionados (.md)
│   │       ├── models/         ← Pydantic models
│   │       ├── llm/            ← wrappers do Anthropic SDK
│   │       └── observability/  ← logs, traces
│   │
│   └── rag/                    ← pipeline RAG reutilizável
│       └── src/axion_rag/
│           ├── ingestion/      ← OCR, chunking
│           ├── retrieval/      ← busca vetorial
│           └── evaluation/     ← métricas de RAG
│
├── apps/                       ← cada produto/serviço
│   ├── whatsapp_agent/         ← agente WhatsApp
│   │   ├── pyproject.toml
│   │   ├── Dockerfile
│   │   └── src/whatsapp_agent/
│   │
│   └── contracts_agent/        ← agente de contratos imobiliários
│       ├── pyproject.toml
│       ├── Dockerfile
│       └── src/contracts_agent/
│
├── infra/                      ← Terraform / scripts GCP
│   ├── modules/
│   │   ├── client_project/     ← módulo: 1 cliente = 1 project
│   │   └── shared/
│   └── environments/
│
├── prompts/                    ← prompts de produção (fonte da verdade)
│   ├── whatsapp/
│   │   └── atendimento_v1.md
│   └── contracts/
│       └── consulta_v1.md
│
├── docs/                       ← documentação técnica
│   ├── architecture.md
│   ├── rag-guide.md
│   ├── gcp-setup.md
│   └── runbooks/
│
└── .github/
    └── workflows/
```

**Regra:** novo cliente nunca cria uma pasta nova no monorepo. O código é o mesmo; o que muda é o **GCP project** e a **configuração** (variáveis de ambiente, dados isolados).

---

## 4. Convenções de código

### Estilo
- Use **type hints sempre**. `mypy --strict` precisa passar.
- Funções e variáveis em `snake_case`, classes em `PascalCase`, constantes em `UPPER_SNAKE_CASE`.
- Docstrings em **português** (cliente é brasileiro). Comentários técnicos podem ficar em inglês.
- Linhas com no máximo 100 caracteres.
- Imports organizados por `ruff` (isort embutido).

### Estrutura de módulos
- Nada de classes "God object". Prefira funções puras + Pydantic models pra dados.
- Dependências externas (Claude API, Postgres, Qdrant) ficam atrás de **interfaces** — facilita teste.
- I/O bloqueante? Use `async`. Cliente HTTP padrão é `httpx`.

### Logging
- Use `structlog`, JSON em produção, console-pretty em dev.
- **Nunca** logar conteúdo de mensagem do cliente final, dados pessoais, ou chaves de API.
- Logue: latência, modelo usado, tokens (input/output), custo estimado, request_id.

### Erros
- Exceções customizadas em `axion_core.errors`. Nada de levantar `Exception` genérico.
- Toda chamada à API do Claude precisa de retry com backoff exponencial (use `tenacity`).
- Erros de LLM (rate limit, timeout, content filter) são tratados separadamente de erros de rede.

---

## 5. Modelos Claude — qual usar quando

A Axion usa três modelos. Escolha sempre o mais barato que atenda à qualidade necessária.

| Modelo | ID da API | Quando usar |
|---|---|---|
| **Claude Haiku 4.5** | `claude-haiku-4-5-20251001` | Atendimento WhatsApp em tempo real, classificação de intenção, extração de entidades, sumarização simples |
| **Claude Sonnet 4.6** | `claude-sonnet-4-6` | Default para o agente de contratos, raciocínio sobre cláusulas, RAG complexo, geração de respostas longas |
| **Claude Opus 4.7** | `claude-opus-4-7` | Apenas tarefas críticas pontuais (revisão jurídica complexa, casos onde Sonnet falha) e desenvolvimento via Claude Code |

### Regras obrigatórias

1. **Sempre use prompt caching** quando o system prompt for >1024 tokens. Cache hit custa 10% do input — economia de 90%.
2. **Sempre versione prompts** em arquivos `.md` em `/prompts`. Nunca hardcode prompt longo no código Python.
3. **Sempre instrumente custo**: salve tokens de input/output e modelo usado em todas as chamadas.
4. **Sempre defina `max_tokens`** explicitamente. Nada de deixar default.
5. **Use Batch API** (50% off) para qualquer processamento assíncrono não-tempo-real (ex: ingestão noturna de contratos, re-classificação em lote).

### Exemplo mínimo de chamada

```python
from anthropic import AsyncAnthropic
from axion_core.prompts import load_prompt

client = AsyncAnthropic()

response = await client.messages.create(
    model="claude-haiku-4-5-20251001",
    max_tokens=1024,
    system=[
        {
            "type": "text",
            "text": load_prompt("whatsapp/atendimento_v1.md"),
            "cache_control": {"type": "ephemeral"},
        }
    ],
    messages=[{"role": "user", "content": user_message}],
)
```

---

## 6. Quando usar LangGraph vs SDK puro

**Use SDK puro (`anthropic`) quando:**
- Conversa linear (turn-by-turn)
- No máximo 1–2 ferramentas
- Não há estado complexo entre turnos
- Exemplo: agente WhatsApp de atendimento

**Use LangGraph quando:**
- Múltiplos passos com decisões condicionais
- Várias ferramentas que se chamam em sequência
- Há revisão humana no meio do fluxo
- Estado persistente entre execuções
- Exemplo: agente de contratos quando precisar buscar → analisar → comparar cláusulas → gerar relatório

**Regra prática:** começa sempre com SDK puro. Migra pra LangGraph só quando o fluxo realmente exigir. Não otimize antes da hora.

---

## 7. Integração WhatsApp

### Estado atual
- **MVP/desenvolvimento**: Evolution API self-hosted (free, baseada em Baileys/WhatsApp Web).
- **Risco**: contas usadas com Evolution podem ser banidas em escala. Aceitável pra demos e clientes pequenos.

### Caminho de produção
- Para cliente em produção real, **migrar para Meta Cloud API** (oficial). Custa ~US$0.05–0.08 por conversa de 24h iniciada, mas é estável e escalável.
- A camada de aplicação (FastAPI) **não deve depender** de Evolution vs Cloud API. Crie uma interface `WhatsAppGateway` em `packages/core` e implemente as duas.

### Webhook
- Endpoint único por cliente: `POST /webhook/whatsapp/{client_id}`.
- Validação de assinatura obrigatória.
- Resposta em <2s sempre. Processamento pesado vai pra fila (Cloud Tasks ou Redis Queue).

---

## 8. RAG — guia rápido para o agente de contratos

Veja `docs/rag-guide.md` para o guia completo. Resumo aqui:

### Pipeline de ingestão (offline, batch)
1. Upload de PDF do contrato → Cloud Storage
2. **Extração**: `docling` (faz OCR + preserva tabelas e estrutura). Fallback: `unstructured`.
3. **Chunking**: por seção/cláusula quando possível, senão semantic chunking (~500–800 tokens, overlap de 100).
4. **Metadados por chunk**: `client_id`, `contract_id`, `contract_type`, `parties`, `signed_date`, `section`, `page`.
5. **Embedding**: `voyage-3` (1024 dims).
6. **Indexação**: Qdrant collection por cliente (isolamento) ou collection única com filtro por `client_id` (mais barato no início — começa assim).

### Pipeline de consulta (online)
1. Pergunta do usuário → reformulação opcional (Haiku) pra melhorar busca.
2. **Busca híbrida**: vetorial (Qdrant) + BM25 (texto). Use Reciprocal Rank Fusion pra combinar.
3. **Re-ranking**: Voyage rerank-2 nos top 20 → top 5.
4. **Geração**: Sonnet 4.6 com os 5 chunks mais relevantes + pergunta original.
5. **Citação obrigatória**: o agente sempre cita `contract_id` e `page` da resposta.

### Regras
- **Nunca** retorne resposta sem citação de fonte.
- Se a confiança for baixa (sem chunks relevantes), o agente diz "não encontrei essa informação no contrato" — **nunca alucina**.
- Avaliação contínua: mantenha um set de ~50 perguntas-padrão por cliente em `packages/rag/evaluation/`.

---

## 9. Git — fluxo e regras

### Branching
- `main`: protegida, só recebe merge via PR aprovado. Deploy automático em ambiente `axion-prod` (próprio) ou via gate manual em projects de cliente.
- `develop`: integração contínua. Deploy automático em `axion-dev`.
- Feature branches: `feat/<descrição-curta>`, `fix/<descrição>`, `chore/<descrição>`, `docs/<descrição>`.
- Branches de cliente: nunca. Configuração de cliente é variável de ambiente, não código.

### Regras invioláveis
- ❌ **Nunca commitar direto na `main`**. Sempre via PR.
- ❌ **Nunca alterar arquivos em `/prompts` sem revisão de um humano** (mesmo que outro humano peça pro Claude). Mudança de prompt vai sempre via PR explícito com label `prompt-change`.
- ❌ **Nunca commitar `.env`, chaves, credenciais GCP, ou qualquer secret**.
- ❌ **Nunca fazer `git push --force` em `main` ou `develop`**.

### Commits
- Padrão **Conventional Commits**: `feat:`, `fix:`, `chore:`, `docs:`, `refactor:`, `test:`.
- Mensagem em **português**, imperativo, primeira linha ≤72 chars.
- Exemplo: `feat: adicionar fallback para Cloud API quando Evolution cair`

### Pull Requests
- Título no padrão Conventional Commit.
- Descrição com: contexto, mudança, como testar, riscos.
- Mínimo 1 review humano. Claude Code pode revisar, mas não substitui review humano.
- CI verde é obrigatório.

---

## 10. GCP — organização e isolamento por cliente

```
Axion Organization (axion.com.br)
├── Folder: Shared Services
│   └── Project: axion-shared          ← Artifact Registry, logs central
├── Folder: Axion Internal
│   ├── Project: axion-dev
│   └── Project: axion-prod
└── Folder: Clients
    ├── Folder: Imobiliária A
    │   ├── Project: client-imobA-dev
    │   └── Project: client-imobA-prod
    └── Folder: Imobiliária B
        ├── ...
```

### Princípios
- **1 cliente = 1 folder com 2 projects** (dev + prod). Sempre.
- Login único via **Cloud Identity / Workspace**. Switch de project pelo seletor superior do console.
- Service accounts por project. Nunca compartilhar SA entre projects.
- Secrets em **Secret Manager** (não em .env em produção).
- Billing consolidado na Organization, com label `client_id` em todos os recursos.

Veja `docs/gcp-setup.md` pra setup passo a passo.

---

## 11. Como o Claude deve trabalhar neste repo

### Antes de começar uma tarefa
1. **Leia este CLAUDE.md inteiro** se ainda não leu nesta sessão.
2. **Leia o README do app/package** que você vai mexer.
3. **Pergunte se algo estiver ambíguo.** Não suponha.
4. Se a tarefa envolve prompt em `/prompts`, **pare e confirme com o humano** antes de editar.

### Durante a tarefa
- Faça **um passo de cada vez**. Mostre o plano antes de executar mudanças grandes.
- Para mudanças >50 linhas, mostre o diff antes de aplicar.
- Rode os testes localmente antes de declarar "pronto". Se não tem teste, escreva um.
- Type-check com `mypy --strict` é parte de "pronto".

### Antes de abrir PR
- [ ] `ruff check .` passa
- [ ] `black --check .` passa
- [ ] `mypy --strict .` passa
- [ ] `pytest` passa
- [ ] CLAUDE.md ou docs atualizados se a mudança afeta padrões
- [ ] Nenhum secret ou .env commitado

### O que o Claude **não** deve fazer sozinho
- Editar arquivos em `/prompts`.
- Fazer merge de PR.
- Rodar `terraform apply` em projects de cliente.
- Criar/destruir recursos GCP em produção.
- Mexer em `infra/environments/prod/`.
- Aceitar tarefas vagas. Sempre clarifique escopo primeiro.

---

## 12. Comandos úteis

```bash
# Setup inicial
uv sync                          # instala deps
uv run pre-commit install        # hooks de git

# Dev loop
uv run ruff check .              # lint
uv run ruff format .             # format
uv run mypy --strict .           # type check
uv run pytest                    # testes
uv run pytest --cov              # com coverage

# Rodar app local
uv run uvicorn whatsapp_agent.main:app --reload
uv run uvicorn contracts_agent.main:app --reload --port 8001

# Avaliação de RAG
uv run python -m axion_rag.evaluation.run --client imobA

# GCP — switch entre projects
gcloud config configurations list
gcloud config configurations activate <nome>
```

---

## 13. Onde encontrar coisas

| Procurando... | Vá em... |
|---|---|
| Como configurar GCP do zero | `docs/gcp-setup.md` |
| Como funciona o RAG da Axion | `docs/rag-guide.md` |
| Decisão arquitetural | `docs/architecture.md` |
| Prompts em produção | `/prompts/` |
| Runbook de incidente | `docs/runbooks/` |
| Modelo Claude e custos | seção 5 deste arquivo |

---

## 14. Mudanças neste arquivo

Este CLAUDE.md é fonte da verdade. Mudanças aqui:
- Vão sempre via PR.
- Precisam de aprovação dos 2 devs da equipe.
- São anunciadas no canal interno.

**Última atualização:** 2026-04-25 (versão inicial)
```