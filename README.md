# uAIInvest

Backend da uAIInvest, um copiloto de inteligência para traders brasileiros. O produto interpreta notícias e explica o contexto do mercado, sem executar ordens nem recomendar compra ou venda.

Este repositório contém só o backend. O frontend é construído no Lovable.

> Antes de programar, leia o [CLAUDE.md](CLAUDE.md). Ele define as regras do produto e como trabalhamos neste projeto.

## Status

🚧 Em desenvolvimento. O código da Fase 1 (fundação do backend) está no repositório. As fases estão descritas na Seção 15 do `CLAUDE.md`.

## Time

| Pessoa | Responsabilidade no ambiente |
|---|---|
| Gustavo Neves | Claude Code, chave da Anthropic API e integração com o Lovable |
| Pedro Leonel | Docker |
| Gabriel Alves | A definir |

## Ferramentas

| Ferramenta | Para que usamos |
|---|---|
| Claude Code | Assistente que ajuda a escrever e revisar o código |
| Anthropic API | Dá acesso aos modelos Claude usados pelos agentes do produto |
| Lovable | Construção do frontend |
| Docker | Roda o backend, o banco e o Redis na sua máquina |
| Make | Cria atalhos para os comandos do projeto |
| Cloudflare Tunnel | Dá um endereço público temporário ao backend local |
| GitLab | Guarda o código do projeto |

## Como as peças se conectam

Duas coisas parecem iguais, mas são separadas:

| | Claude Code | Anthropic API |
|---|---|---|
| **Quem usa** | Nós, enquanto desenvolvemos | O backend, quando estiver rodando |
| **Como entra** | Login no navegador | Chave `ANTHROPIC_API_KEY` |
| **Onde fica** | Na sua conta do Claude Code | Só no arquivo `.env` |

O Lovable se conecta ao Claude Code por **MCP**, um padrão que permite ao Claude usar ferramentas externas. É isso que deixa o Claude listar e consultar seus projetos do Lovable.

## Guia de configuração

Siga as etapas na ordem. Os comandos são para Windows, no PowerShell.

### Resumo para quem já tem tudo instalado

Com o Docker Desktop aberto, rode este comando dentro da pasta do projeto. Ele gera o `.env`, sobe os serviços e cria as tabelas:

```powershell
make setup
```

O `make setup` usa o Docker, mas não o instala nem o abre. Se for a sua primeira vez, siga as etapas abaixo.

### Etapa 1: Instale os pré-requisitos

- [Git for Windows](https://git-scm.com/downloads/win): baixa e envia o código.
- [Docker Desktop](https://www.docker.com/products/docker-desktop/): roda os serviços do projeto. Ele usa o WSL 2 no Windows e pode pedir para ativá-lo.
- [VS Code](https://code.visualstudio.com/): editor de código.
- **Make:** executa os atalhos do projeto, que ficam no arquivo `Makefile`. Com ele, você digita `make up` em vez de um comando longo.

Instale o Make pelo PowerShell:

```powershell
winget install --id ezwinports.make --exact
```

Feche o terminal, abra outro e confira com `make --version`. Se o comando ainda não for reconhecido, ou se o instalador pedir, reinicie o computador.

Você também precisa de uma chave SSH cadastrada no GitLab. Ela identifica o seu computador sem pedir senha. Siga o [guia oficial do GitLab](https://docs.gitlab.com/user/ssh/) e teste com:

```powershell
ssh -T git@gitlab.com
```

A resposta esperada começa com `Welcome to GitLab`.

### Etapa 2: Clone o projeto

Clonar é baixar uma cópia do repositório. O time trabalha a partir da branch `develop`:

```powershell
git clone git@gitlab.com:uaiinvest-group/UAIinvest-project.git
cd UAIinvest-project
git checkout develop
code .
```

O último comando abre a pasta no VS Code.

### Etapa 3: Instale o Claude Code

No PowerShell, execute:

```powershell
irm https://claude.ai/install.ps1 | iex
```

Feche o terminal, abra outro e confira a instalação:

```powershell
claude --version
claude doctor
```

O primeiro comando mostra a versão. O segundo verifica se a instalação tem algum problema.

#### Se aparecer "claude não é reconhecido"

O Windows não está encontrando o programa porque a pasta dele não está no `Path`, a lista de pastas onde o sistema procura comandos. Este comando adiciona a pasta somente se ela ainda não estiver lá:

```powershell
$bin = "$env:USERPROFILE\.local\bin"
$path = [Environment]::GetEnvironmentVariable("Path", "User")
if (($path -split ";") -notcontains $bin) {
  [Environment]::SetEnvironmentVariable("Path", "$path;$bin", "User")
}
```

Depois, reinicie o VS Code para ele carregar o novo `Path`.

### Etapa 4: Entre no Claude Code

No terminal integrado do VS Code, dentro da pasta do projeto, execute:

```powershell
claude
```

1. Confirme que confia na pasta do projeto. Sem essa confirmação, as configurações do repositório não são aplicadas.
2. Quando o navegador abrir, entre com a **conta Admin da uAIInvest**, que é compartilhada pelo time. Peça o acesso ao responsável pelo Claude Code.
3. No Claude Code, digite `/status` para confirmar a conta conectada.

A conta precisa ter um plano pago, porque o plano gratuito não inclui o Claude Code. Nunca coloque a senha da conta em arquivos do projeto.

### Etapa 5: Conecte o Lovable ao Claude Code

O arquivo `.claude/settings.json` só **habilita** o plugin do Lovable para o projeto. Cada pessoa ainda precisa instalá-lo uma vez na própria máquina.

1. Saia do Claude Code com `/exit` e instale o plugin:

   ```powershell
   claude plugin install lovable@claude-plugins-official --scope project
   ```

2. Abra o Claude Code novamente com `claude` e digite `/mcp`.
3. Selecione `plugin:lovable:lovable`, autentique e entre na sua conta do Lovable pelo navegador.
4. Para testar, peça ao Claude:

   ```text
   List my Lovable projects
   ```

#### Quais permissões liberar

Ao usar uma ferramenta do Lovable, o Claude pede sua autorização. A opção **"Yes, and don't ask again"** evita novas perguntas, então use-a com cuidado:

| Tipo de ação | Exemplos | O que fazer |
|---|---|---|
| Só leitura | `list_projects`, `list_workspaces`, `read_file` | Pode liberar |
| Altera ou publica | `send_message`, `deploy_project`, `query_database` | Mantenha a confirmação |

As ações do segundo grupo atuam na sua conta real: `send_message` gasta créditos e edita o projeto, `deploy_project` publica o app e `query_database` pode alterar o banco do Lovable.

### Etapa 6: Gere o arquivo `.env`

O `.env` guarda as **variáveis de ambiente**, que são as configurações e senhas usadas na sua máquina. Ele nunca vai para o GitLab, enquanto o `.env.example` é o modelo público, sem segredos.

```powershell
make env
```

O comando copia os valores do modelo e pede a chave da Anthropic. Ao colar, nada aparece na tela, e isso é normal. Se ainda não tiver a chave, aperte Enter para deixá-la vazia.

Se o `.env` já existir, o comando o mantém intacto. Para gerar de novo, tenha a chave em mãos e apague o arquivo antes.

#### O que cada variável faz

Hoje, a única variável a preencher é a chave da Anthropic. Os demais valores já vêm prontos do modelo:

| Variável | O que é | O que fazer agora |
|---|---|---|
| `ANTHROPIC_API_KEY` | Chave de acesso à Anthropic API | Colar quando tiver. Na Fase 1, o backend ainda não chama a API e funciona com ela vazia |
| `DATABASE_URL` | Endereço do banco de dados | Manter |
| `REDIS_URL` | Endereço do Redis | Manter |
| `DEBUG`, `ENV`, `ALLOWED_ORIGINS` | Configurações do app | Manter |
| `NEWS_FEED_URLS` | Fontes de notícias | Manter |
| `BRAPI_TOKEN` | Cotações da B3 | Deixar vazio até a Fase 2 |
| `VOYAGE_API_KEY` | Embeddings das notícias | Deixar vazio até a Fase 3 |

#### Como obter a chave da Anthropic

1. Cada desenvolvedor usa a própria chave. Peça a sua ao responsável pela Anthropic API. Se você for o responsável, crie a chave em [platform.claude.com](https://platform.claude.com), na área de API Keys, selecione um workspace e use um nome como `uaiinvest-dev-pedro`.
2. Copie e guarde a chave em um lugar seguro, fora do projeto. O Console só mostra a chave completa uma vez, na criação.
3. Cole a chave quando o `make env` pedir. Se o `.env` já existir, abra o arquivo e cole a chave, sem aspas e sem espaços:

   ```dotenv
   ANTHROPIC_API_KEY=sua-chave-aqui
   ```

4. Confirme que ela funciona:

   ```powershell
   make check-key
   ```

   `Chave valida.` significa que a API aceitou a chave. Se ela for recusada ou estiver vazia, o Make também mostra uma linha com `Error 1`, indicando apenas que a verificação não passou.

Gerar o `.env` não cria uma chave nova. A mesma chave continua valendo enquanto não for desativada nem expirar, então você pode reutilizá-la sempre que recriar o arquivo.

> **Cuidados com a chave:**
> - Não defina `ANTHROPIC_API_KEY` como variável global do Windows. Se fizer isso, o Claude Code pode usar a chave e cobrar pela API.
> - Não envie a chave pelo GitLab nem a cole em conversas ou arquivos versionados. Se ela vazar, desative-a no Console e crie outra.

### Etapa 7: Suba o ambiente com Docker

O Docker roda cada serviço em um **container**, um ambiente isolado. Assim, todos do time usam as mesmas versões, sem instalar banco ou Python na máquina.

| Serviço | Função | Porta |
|---|---|---|
| `app` | API do backend (FastAPI) | 8000 |
| `db` | Banco de dados (PostgreSQL com pgvector) | 5432 |
| `redis` | Cache (Redis) | 6379 |

O Docker Desktop pode não abrir sozinho quando o computador liga. Antes de continuar:

1. Abra o Docker Desktop e espere aparecer **Engine running** no canto inferior esquerdo.
2. Confira no terminal:

   ```powershell
   docker ps
   ```

   Se aparecer uma tabela, o Docker está pronto. Ela pode estar vazia, porque os containers do projeto ainda não foram criados.

Depois, suba o ambiente:

```powershell
make up
```

Esse atalho monta a imagem do backend, inicia os serviços em segundo plano e espera todos ficarem saudáveis. A primeira vez pode demorar alguns minutos.

Depois, crie as tabelas do banco. Esse processo se chama **migration**:

```powershell
make migrate
```

> Não pule esta etapa. Sem ela, o `/health` responde normalmente, mas as rotas que usam tabelas retornam erro 500.

### Etapa 8: Confira se tudo funcionou

Abra estes endereços no navegador:

- <http://localhost:8000/health>: mostra a saúde do backend.
- <http://localhost:8000/docs>: mostra a documentação interativa da API.

Em `/health`, a resposta esperada é:

```json
{"status":"ok","db":"ok","redis":"ok"}
```

### Comandos do dia a dia

| Comando | O que faz |
|---|---|
| `make` | Lista todos os atalhos |
| `make ps` | Mostra os serviços e o estado de cada um |
| `make logs` | Acompanha os logs do backend (`Ctrl+C` para sair) |
| `make down` | Desliga os serviços e mantém os dados |
| `make up` | Liga os serviços novamente |
| `make migrate` | Atualiza as tabelas quando chegar uma migration nova |

> **Cuidado:** `docker compose down -v` apaga o volume do banco, ou seja, todos os dados locais.

## Acesse o backend pelo Lovable com Cloudflare Tunnel

O backend roda em `localhost`, um endereço que só existe na sua máquina. O **túnel** cria um endereço público temporário que leva até ele, permitindo que o frontend hospedado no Lovable faça as chamadas.

Usamos o **Quick Tunnel**, que não exige conta na Cloudflare. Instale uma vez:

```powershell
winget install --id Cloudflare.cloudflared --exact
```

Abra um novo terminal, deixe o backend rodando e execute:

```powershell
cloudflared tunnel --url http://localhost:8000
```

O comando mostra um endereço terminado em `trycloudflare.com`. Use-o como URL do backend no Lovable e mantenha o terminal aberto. Para desligar, aperte `Ctrl+C`.

> **Cuidados com o túnel:**
> - O backend ainda não tem autenticação, então qualquer pessoa com o endereço consegue acessá-lo. Ligue o túnel só enquanto estiver testando.
> - O endereço muda toda vez que o túnel é iniciado, então será preciso atualizá-lo no Lovable.
> - O Quick Tunnel não é para produção e não tem garantia de disponibilidade.

## Pendências conhecidas

Estes pontos ainda impedem o frontend de usar o backend de ponta a ponta:

- **Streaming do chat:** o Quick Tunnel não suporta SSE, a tecnologia que o Agente de Atendimento vai usar na Fase 2. Quando chegarmos lá, precisaremos de um túnel nomeado da Cloudflare, que exige conta e um domínio próprio.
- **Criação de usuários e sessões:** a API ainda não tem rotas para isso. Por esse motivo, salvar perfil ou enviar mensagem no chat retorna erro 409. O time ainda vai decidir como resolver.

## Problemas comuns

| Problema | Causa provável | Solução |
|---|---|---|
| `make` não é reconhecido | O Make não foi instalado ou o terminal é antigo | Veja a [Etapa 1](#etapa-1-instale-os-pré-requisitos) e abra um novo terminal |
| `claude` não é reconhecido | A pasta do programa não está no `Path` | Veja a [Etapa 3](#etapa-3-instale-o-claude-code) |
| Lovable mostra `Needs authentication` | Falta autenticar | Rode `/mcp` no Claude Code |
| `Plugin ... isn't installed here` | O plugin só está habilitado | Veja a [Etapa 5](#etapa-5-conecte-o-lovable-ao-claude-code) |
| `env file ... .env not found` | O `.env` não foi criado | Veja a [Etapa 6](#etapa-6-gere-o-arquivo-env) |
| `failed to connect to the docker API` | O Docker Desktop está fechado | Abra-o e espere aparecer **Engine running** |
| `port is already allocated` | Outro programa usa a porta | Feche o programa que usa a porta 8000, 5432 ou 6379 |
| `/health` retorna 503 | O banco ou o Redis está fora do ar | Rode `docker compose ps` e veja os logs |
| Rota retorna 500 | Faltou a migration | Rode `make migrate` |
| Perfil ou chat retorna 409 | Usuário ou sessão não existe | Veja as [pendências](#pendências-conhecidas) |
