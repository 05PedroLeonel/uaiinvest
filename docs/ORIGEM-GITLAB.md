# Origem no GitLab

Este repositório foi montado em 03/12/2026 a partir dos três projetos do grupo `uaiinvest-group` no GitLab.
**Nada foi alterado no GitLab:** tudo foi apenas lido.

## Branches de arquivo (cópias exatas)

Cada branch abaixo é a cópia fiel de uma branch do GitLab, **com todo o histórico**. Os códigos dos commits são os
mesmos do GitLab, o que garante, pela forma como o git funciona, que cada arquivo e cada versão são idênticos, letra
por letra.

| Branch aqui | Origem no GitLab | Último commit | Commits |
| --- | --- | --- | --- |
| `gitlab/backend/main` | `UAIinvest-project` → `main` | `95b4b7c9` | 21 |
| `gitlab/backend/develop` | `UAIinvest-project` → `develop` | `6c320cb7` | 25 |
| `gitlab/backend/docs/briefing-sessao-retomada` | `UAIinvest-project` → `docs/briefing-sessao-retomada` | `656bacdb` | 28 |
| `gitlab/repo-frontend/main` | `repo-frontend` → `main` | `07e49ebe` | 16 |
| `gitlab/my-repo-connections/main` | `my-repo-connections` (my-repo-Front) → `main` | `cb11a96e` | 6 |

Observações:

- O `my-repo-Front` é uma versão anterior do `repo-frontend`: o commit `cb11a96e` faz parte do histórico dos dois.
- Essas branches são arquivo. Não trabalhe nelas; o projeto continua na `main`.

## Como a cópia foi conferida

- **Backend:** o histórico veio da cópia local do projeto. Os três commits de ponta batem com os do GitLab, e o
  `git fsck --full --strict` não acusou nenhum problema.
- **Frontend:** cada arquivo de cada versão foi baixado do GitLab pela sua impressão digital (SHA-1 do git) e
  conferido. Ao todo são 99 arquivos únicos, incluindo a logo e o ícone. Os 16 commits foram remontados e saíram com
  os mesmos códigos do GitLab.
- **Senhas e chaves:** todo o histórico foi varrido atrás de chaves e senhas antes de publicar, e nada foi
  encontrado. Só aparecem valores de teste (`test-key-not-real`) e a senha do banco local de desenvolvimento (que
  roda só no Docker da máquina). O arquivo `.env`, que guarda as chaves de verdade, nunca entra no git.

## O que mudou na `main`

- `backend/`: idêntico à branch `docs/briefing-sessao-retomada`, a mais recente, que já contém a `develop` e a
  `main`. O histórico do backend continua ligado à `main` (veja `git log -- backend`).
- `frontend/`: o código do `repo-frontend` (`07e49ebe`) adaptado para site estático no GitHub Pages, no mesmo padrão
  dos outros projetos. As telas, os textos, o design e a logo são os mesmos. Mudou só a "casca":
  - saiu a parte de servidor (SSR do TanStack Start, `server.ts`, `start.ts`) e o que era específico do Lovable
    (configuração do Vite, relatório de erros, `.lovable/`, `bun.lock`);
  - entrou o roteamento depois do `#`, as fontes servidas pelo próprio site, a política de segurança (CSP), `npm`
    com versões fixas (as mesmas que o Lovable usava), testes e a publicação automática.
