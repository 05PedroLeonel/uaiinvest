import { useState } from "react";
import { createFileRoute } from "@tanstack/react-router";
import { NewsCard } from "@/components/news-card";
import { MOCK_NEWS } from "@/lib/mock-data";
import { cn } from "@/lib/utils";

export const Route = createFileRoute("/pesquisa")({
  head: () => ({
    meta: [
      { title: "Pesquisa · uAIInvest" },
      {
        name: "description",
        content:
          "Feed completo do Agente de Pesquisa: notícias de mercado com interpretação de IA, filtros por ativo, mercado e período.",
      },
    ],
  }),
  component: PesquisaPage,
});

const MARKET_FILTERS = ["Todos", "Bolsa", "Dólar", "Juros", "Commodities"];
const PERIOD_FILTERS = ["24h", "7d", "30d"];

function PesquisaPage() {
  const [market, setMarket] = useState("Todos");
  const [period, setPeriod] = useState("24h");
  const [ticker, setTicker] = useState("");

  const filtered = MOCK_NEWS.filter((n) => {
    if (ticker && !JSON.stringify(n).toLowerCase().includes(ticker.toLowerCase()))
      return false;
    return true;
  });

  return (
    <div className="mx-auto max-w-7xl p-6">
      <header className="mb-6">
        <div className="flex items-center gap-2">
          <span className="inline-flex h-2 w-2 animate-pulse rounded-full bg-success" />
          <h1 className="text-xl font-semibold tracking-tight">Agente de Pesquisa</h1>
        </div>
        <p className="mt-1 text-sm text-muted-foreground">
          Interpretações contextuais das notícias que movem o mercado. Fala de
          possíveis reações — nunca de compra ou venda.
        </p>
      </header>

      <div className="mb-6 flex flex-wrap items-center gap-3 rounded-md border border-border bg-card/40 p-3">
        <input
          value={ticker}
          onChange={(e) => setTicker(e.target.value)}
          placeholder="Filtrar por ticker (ex: PETR4)"
          className="w-48 rounded-md border border-border bg-background px-3 py-1.5 text-xs font-mono outline-none placeholder:text-muted-foreground focus:border-primary/60"
        />
        <FilterGroup label="Mercado" options={MARKET_FILTERS} value={market} onChange={setMarket} />
        <FilterGroup label="Período" options={PERIOD_FILTERS} value={period} onChange={setPeriod} />
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {filtered.map((n) => (
          <NewsCard key={n.id} news={n} variant="expanded" />
        ))}
      </div>
    </div>
  );
}

function FilterGroup({
  label,
  options,
  value,
  onChange,
}: {
  label: string;
  options: string[];
  value: string;
  onChange: (v: string) => void;
}) {
  return (
    <div className="flex items-center gap-2">
      <span className="font-mono text-[10px] uppercase tracking-widest text-muted-foreground">
        {label}
      </span>
      <div className="flex overflow-hidden rounded-md border border-border">
        {options.map((o) => (
          <button
            key={o}
            onClick={() => onChange(o)}
            className={cn(
              "px-2.5 py-1 text-xs transition-colors",
              value === o
                ? "bg-primary text-primary-foreground"
                : "bg-background text-muted-foreground hover:text-foreground",
            )}
          >
            {o}
          </button>
        ))}
      </div>
    </div>
  );
}
