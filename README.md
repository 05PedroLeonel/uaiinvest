# Nome do Projeto
UAIinvest

## Descrição

UAIinvest é uma plataforma de investimento que visa facilitar o acesso dos investidores ao mercado financeiro. Com uma interface simples e intuitiva.
## Ferramentas

- Claude
- Lovable
- ChatGPT
- Anthropic API

## 🛠️ Configuração do Ambiente de Desenvolvimento (Claude Code + Lovable)

Este projeto utiliza o **Claude Code** integrado ao **Lovable** via protocolo MCP para acelerar o desenvolvimento. Quando você clonar ou atualizar este repositório na sua máquina, siga os passos abaixo para ativar o ecossistema de ferramentas:

### Passo 1: Instalar o Claude Code na Máquina
Certifique-se de ter a CLI do Claude Code instalada globalmente no seu sistema operacional. Abra o terminal e execute:

* **Windows (PowerShell):**
  ```powershell
  irm https://claude.ai/install.ps1 | iex

## Passo 2: Inicializar o Claude Code no Projeto
Com a pasta do projeto aberta no VS Code, abra o terminal integrado e inicie a CLI digitando: 
claude.

Na primeira execução, o Claude abrirá o navegador para você realizar o login com a sua conta da Anthropic, no caso a conta Admin da UaiInvest.

## Passo 2.1: Possível falha ao usar o comando "claude"
Execute o comando abaixo no PowerShell e reinicie o VS Code(APENAS SE O COMANDO claude FALHAR):
[Environment]::SetEnvironmentVariable("Path", [Environment]::GetEnvironmentVariable("Path", "User") + ";$env:USERPROFILE\.local\bin", "User")

## Passo 3: Passo 3: Autenticação e Vínculo com o Lovable MCP

Como o arquivo .claude/settings.json já está no repositório, o Claude detectará o plugin do Lovable automaticamente. Para realizar o vínculo com a sua conta:

1 - Dentro do prompt interativo do Claude Code, digite:
List my Lovable projects

2 - Um link de autenticação será gerado. Abra-o no navegador, faça login na sua conta do Lovable e autorize o acesso.

3 - De volta ao terminal, o Claude perguntará: "Do you want to proceed?".

4 - Use as setas do teclado e selecione a Opção 2 (Yes, and don't ask again for plugin:lovable...) e aperte Enter.


## Status

🚧 Em planejamento.

## Membros

- Gustavo Neves 
- Pedro Leonel
- Gabriel Alves