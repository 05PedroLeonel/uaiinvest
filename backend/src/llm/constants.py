"""IDs de modelo Claude usados pela uAIInvest (Seção 11 do CLAUDE.md).

Estas constantes são a fonte da verdade dos IDs. Nenhum outro módulo do
código deve escrever um ID de modelo como string literal — importe daqui.

Escolha do modelo por função (Seção 11):
- HAIKU  → triagem de relevância e detecção de modo (alto volume, tarefa simples)
- SONNET → análise contextual, Atendimento Modo A e B (equilíbrio custo/qualidade)
- OPUS   → escalada pontual do Modo B e desenvolvimento via Claude Code
"""

from __future__ import annotations

from typing import Final

HAIKU: Final[str] = "claude-haiku-4-5-20251001"
SONNET: Final[str] = "claude-sonnet-4-6"
OPUS: Final[str] = "claude-opus-4-7"

#: Todos os modelos suportados — usado por costs.py e validações.
ALL_MODELS: Final[tuple[str, ...]] = (HAIKU, SONNET, OPUS)
