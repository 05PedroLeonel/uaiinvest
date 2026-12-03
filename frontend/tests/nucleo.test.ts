// Testes do núcleo do frontend (rodam com `npm test`, sem navegador).
// Rodam antes de cada publicação no GitHub Pages: se algum falhar, o site não é publicado.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync, readdirSync, statSync } from "node:fs";
import { join } from "node:path";

import {
  MOCK_ASSETS,
  MOCK_CHAT,
  MOCK_NEWS,
  MOCK_PROFILE,
  HORIZONS,
  MARKETS,
  SECTORS,
  STYLES,
  directionArrow,
  directionColor,
  timeAgo,
  type Direction,
} from "../src/lib/mock-data.ts";

const DIRECOES: Direction[] = ["positivo", "negativo", "neutro", "ambiguo"];

test("cada direção de mercado tem seta e cor próprias", () => {
  assert.deepEqual(DIRECOES.map(directionArrow), ["↑", "↓", "→", "?"]);
  const cores = DIRECOES.map(directionColor);
  assert.equal(new Set(cores).size, DIRECOES.length);
  assert.match(directionColor("positivo"), /text-success/);
  assert.match(directionColor("negativo"), /text-destructive/);
  assert.match(directionColor("ambiguo"), /text-warning/);
});

test("timeAgo escreve o tempo em português", () => {
  const ha = (ms: number) => new Date(Date.now() - ms).toISOString();
  assert.equal(timeAgo(ha(30 * 1000)), "há 30s");
  assert.equal(timeAgo(ha(5 * 60 * 1000)), "há 5 min");
  assert.equal(timeAgo(ha(3 * 60 * 60 * 1000)), "há 3h");
  assert.equal(timeAgo(ha(2 * 24 * 60 * 60 * 1000)), "há 2d");
});

test("notícias de exemplo têm o formato que o backend vai devolver", () => {
  const ids = new Set<string>();
  for (const n of MOCK_NEWS) {
    assert.ok(!ids.has(n.id), `id repetido: ${n.id}`);
    ids.add(n.id);
    assert.ok(n.headline.length > 10);
    assert.ok(n.confidence >= 0 && n.confidence <= 100);
    assert.ok(n.affected_tickers.length > 0);
    assert.ok(n.alternative_scenarios.length > 0);
    assert.ok(
      n.image_url.startsWith("https://images.unsplash.com/"),
      "foto fora da política de segurança (CSP)",
    );
    for (const d of Object.values(n.affected_markets)) assert.ok(DIRECOES.includes(d));
    assert.ok(!Number.isNaN(Date.parse(n.created_at)));
  }
});

test("perfil de exemplo só usa opções que existem na tela de perfil", () => {
  const ids = (l: { id: string }[]) => l.map((x) => x.id);
  for (const s of MOCK_PROFILE.sectors) assert.ok(ids(SECTORS).includes(s), s);
  for (const m of MOCK_PROFILE.markets) assert.ok(ids(MARKETS).includes(m), m);
  assert.ok(ids(STYLES).includes(MOCK_PROFILE.style));
  assert.ok(ids(HORIZONS).includes(MOCK_PROFILE.horizon));
});

test("ativos de exemplo têm máxima >= mínima e o ticker como chave", () => {
  for (const [k, a] of Object.entries(MOCK_ASSETS)) {
    assert.equal(k, a.ticker);
    assert.ok(a.high >= a.low, a.ticker);
  }
});

// Regra do produto (CLAUDE.md do backend): o uAIInvest é informacional e
// nunca recomenda compra ou venda. Nenhum texto exibido pode mandar comprar/vender.
test("nenhum texto do site recomenda comprar ou vender", () => {
  const proibido =
    /\b(compre|venda já|vá vender|recomendamos (a )?(compra|venda)|hora de comprar|hora de vender|é compra|é venda)\b/i;
  const textos = [
    ...MOCK_NEWS.flatMap((n) => [
      n.headline,
      n.summary,
      n.contextual_reading,
      ...n.alternative_scenarios,
    ]),
    ...MOCK_CHAT.map((m) => m.content),
  ];
  for (const t of textos) assert.doesNotMatch(t, proibido, t);
});

test("todas as páginas carregam o aviso de que não há recomendação", () => {
  const raiz = new URL("../src/", import.meta.url).pathname;
  const arquivos: string[] = [];
  const andar = (d: string) => {
    for (const f of readdirSync(d)) {
      const p = join(d, f);
      if (statSync(p).isDirectory()) andar(p);
      else if (p.endsWith(".tsx")) arquivos.push(p);
    }
  };
  andar(raiz);
  const tudo = arquivos.map((f) => readFileSync(f, "utf8")).join("\n");
  assert.match(tudo, /Não recomenda compra ou venda/);
  assert.match(tudo, /Não é\s+recomendação de compra ou venda/);
});
