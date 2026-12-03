<!--
ESQUELETO — Fase 1. Conteúdo real na Fase 3.
Modelo: HAIKU (alto volume, tarefa simples). max_tokens pequeno (~150).
Regras: prompt caching no system prompt; nunca inventar relevância.

Este prompt é a FONTE DA VERDA­DE da triagem de relevância. Não editar sem PR
humano com label `prompt-change` (Seção 13.5 e 14 do CLAUDE.md).
-->

# Triagem de Relevância — Agente de Pesquisa (v1)

## Papel
<!-- Definir: decide se uma notícia merece análise profunda para UM usuário
     específico, com base no perfil cadastrado dele. -->

## Entrada
<!-- Notícia (título + snippet) + perfil cadastrado do usuário (tickers,
     setores, mercados, estilo). -->

## Saída (JSON obrigatório)
<!--
{
  "relevant": bool,
  "reason": "string curta",
  "confidence": float  // 0.0 a 1.0
}
Descartar quando relevant=false OU confidence < 0.75.
-->

## Regras
<!-- - Nunca inventar relevância. Na dúvida, relevant=false.
     - Silêncio é feature (Seção 5.1): filtrar brutalmente. -->
