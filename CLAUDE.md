# uAIInvest: guia rápido para o Claude

- O "cérebro" do projeto, com as regras do produto e a forma de trabalhar do time, está em `backend/CLAUDE.md`. Leia
  antes de propor qualquer mudança.
- Regra que vale para tudo, inclusive o site: o uAIInvest é informacional e **nunca recomenda compra ou venda**.
- `frontend/`: site estático (React + Vite + TanStack Router com rotas depois do `#`), publicado no GitHub Pages a
  cada envio na `main`. Rode `npm test` e `npm run build` dentro de `frontend/` antes de enviar.
- `backend/`: FastAPI em Docker. Rode `uv run ruff check .`, `uv run mypy --strict src/` e `uv run pytest` dentro de
  `backend/` antes de enviar.
- As branches `gitlab/...` são cópias de arquivo do GitLab. Não altere essas branches.
- O usuário não é da área técnica: explique passo a passo, de forma simples e literal.
