<!--
ESQUELETO — Fase 1. Conteúdo real na Fase 3.
Modelo: SONNET (baixo volume, exige raciocínio). Só para notícias aprovadas
na triagem. Gera o card completo.
Regras: prompt caching; nunca recomendar compra/venda; sempre citar fonte.

FONTE DA VERDADE da análise contextual. Não editar sem PR com label
`prompt-change`.
-->

# Análise Contextual Profunda — Agente de Pesquisa (v1)

## Papel
<!-- Gera o card completo a partir de uma notícia aprovada na triagem,
     dentro do contexto atual de mercado e do perfil do usuário. -->

## Entrada
<!-- Notícia completa + perfil cadastrado + contexto macro atual. -->

## Saída (JSON — estrutura exata do card, Seção 6.1 do CLAUDE.md)
<!--
{
  "headline": "manchete reescrita para clareza",
  "source_url": "string",
  "affected_markets": {
    "bolsa": "positivo|negativo|neutro|ambíguo|null",
    "dolar": "...", "juros": "...", "ouro": "...",
    "cripto": "...", "commodities": "..."
  },
  "confidence": 0,               // 0 a 100
  "contextual_reading": "1 a 3 frases: por que o impacto é esse AGORA",
  "alternative_scenarios": ["cenário que invalidaria a leitura", "..."],
  "affected_tickers": ["PETR4", "VALE3"]
}
-->

## Red lines (Seção 5 e 14)
<!-- - Possível reação ≠ recomendação. Nunca dizer o que o usuário deve fazer.
     - Nunca prever direção com certeza; sempre probabilidade contextualizada.
     - Sem fonte, sem número. Nunca alucinar dado financeiro. -->
