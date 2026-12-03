# uAIInvest

**Inteligência de mercado com IA para traders brasileiros.** O uAIInvest acompanha as notícias que movem o mercado
e explica o contexto de cada uma para o perfil de quem usa. É uma ferramenta informacional: não é corretora, não
executa ordens e **nunca recomenda compra ou venda**.

Site: https://05pedroleonel.github.io/uaiinvest/

## O que tem aqui

| Pasta | O que é | Como roda |
| --- | --- | --- |
| [`frontend/`](frontend) | O site: dashboard, pesquisa, atendimento, busca de ativo e perfil | Estático, publicado no GitHub Pages |
| [`backend/`](backend) | A API em Python (FastAPI) com os agentes de Pesquisa e Atendimento | Docker na máquina; hospedagem definida depois |

Antes de mexer no backend, leia o [`backend/CLAUDE.md`](backend/CLAUDE.md): ele traz as regras do produto e como
o time trabalha.

## Como funciona

**Frontend (o site)**

- Feito em React com Vite, Tailwind e componentes shadcn/ui. Veio do Lovable e agora é mantido direto aqui, sem
  depender dele.
- Hoje mostra **dados de exemplo** (`frontend/src/lib/mock-data.ts`), já no formato que o backend vai devolver.
- Os endereços das páginas ficam depois do `#` (ex.: `.../uaiinvest/#/pesquisa`). Assim qualquer link ou F5 abre a
  página certa no GitHub Pages, que só serve arquivos.
- Fontes servidas pelo próprio site e uma política de segurança (CSP) que só libera o próprio site e as fotos de
  exemplo.

**Backend (a API)**

- Python 3.12, FastAPI, SQLAlchemy, PostgreSQL com pgvector e Redis, tudo em Docker.
- O passo a passo de instalação no Windows está no [`backend/README.md`](backend/README.md) (`make setup`).

## Publicação automática

| Quando | O que acontece |
| --- | --- |
| Envio na `main` que mexe em `frontend/` | O GitHub Actions roda os testes, compila e publica o site no GitHub Pages |
| Envio na `main` (ou pull request) que mexe em `backend/` | O GitHub Actions roda lint (ruff), tipagem (mypy strict) e os testes (pytest) |

Se um teste falhar, nada é publicado.

## Desenvolvimento

**Frontend**

```bash
cd frontend
npm install
npm run dev          # http://127.0.0.1:4321
npm test             # testes do núcleo (Node 22.18+)
npm run build        # confere os tipos e gera o site em frontend/dist
```

**Backend**

```bash
cd backend
uv sync --all-extras --dev
uv run pytest
```

## De onde veio

O projeto foi trazido do GitLab (`uaiinvest-group`) sem nenhuma alteração por lá. As versões originais estão
guardadas, exatamente iguais e com todo o histórico, nas branches `gitlab/...`. Os detalhes estão em
[`docs/ORIGEM-GITLAB.md`](docs/ORIGEM-GITLAB.md).
