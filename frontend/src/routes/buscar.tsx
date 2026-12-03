import { useMemo, useState } from "react";
import { createFileRoute } from "@tanstack/react-router";
import { Search } from "lucide-react";
import { CandleChart } from "@/components/candle-chart";
import { MOCK_ASSETS } from "@/lib/mock-data";
import { cn } from "@/lib/utils";

export const Route = createFileRoute("/buscar")({
  head: () => ({
    meta: [
      { title: "Buscar ativo · uAIInvest" },
      {
        name: "description",
        content:
          "Busque um ativo por ticker ou nome e veja cotação, gráfico e fundamentos.",
      },
    ],
  }),
  component: BuscarPage,
});

function BuscarPage() {
  const [query, setQuery] = useState("PETR4");
  const list = useMemo(() => Object.values(MOCK_ASSETS), []);
  const match =
    list.find(
      (a) =>
        a.ticker.toLowerCase() === query.toLowerCase() ||
        a.name.toLowerCase().includes(query.toLowerCase()),
    ) ?? null;

  return (
    <div className="mx-auto max-w-5xl p-6">
      <h1 className="text-xl font-semibold tracking-tight">Buscar ativo</h1>
      <p className="mt-1 text-sm text-muted-foreground">
        Digite ticker ou nome. Cotações reais virão da BRApi.
      </p>

      <div className="mt-5 flex items-center gap-2 rounded-md border border-border bg-card/40 p-2">
        <Search className="ml-2 h-4 w-4 text-muted-foreground" />
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Ex: PETR4, Vale, dólar"
          className="flex-1 bg-transparent px-1 py-1.5 font-mono text-sm outline-none placeholder:text-muted-foreground"
        />
      </div>

      {match ? (
        <AssetPanel asset={match} />
      ) : (
        <div className="mt-6 rounded-md border border-dashed border-border p-8 text-center text-sm text-muted-foreground">
          Nenhum ativo encontrado para "{query}".
        </div>
      )}
    </div>
  );
}

function AssetPanel({ asset }: { asset: (typeof MOCK_ASSETS)[string] }) {
  const up = asset.change_percent >= 0;
  return (
    <div className="mt-6 space-y-4">
      <div className="rounded-md border border-border bg-card/40 p-5">
        <div className="flex flex-wrap items-baseline gap-x-4 gap-y-1">
          <span className="font-mono text-2xl font-bold">{asset.ticker}</span>
          <span className="text-sm text-muted-foreground">{asset.name}</span>
          <div className="ml-auto flex items-baseline gap-3">
            <span className="font-mono text-2xl font-semibold">
              R$ {asset.price.toFixed(2)}
            </span>
            <span
              className={cn(
                "font-mono text-sm",
                up ? "text-success" : "text-destructive",
              )}
            >
              {up ? "+" : ""}
              {asset.change_percent.toFixed(2)}%
            </span>
          </div>
        </div>
        <div className="mt-4 grid grid-cols-2 gap-4 sm:grid-cols-4">
          <Stat label="Máx dia" value={asset.high.toFixed(2)} />
          <Stat label="Mín dia" value={asset.low.toFixed(2)} />
          <Stat
            label="Volume"
            value={asset.volume ? (asset.volume / 1_000_000).toFixed(1) + " Mi" : "—"}
          />
          <Stat label="Fonte" value="BRApi (ao vivo)" small />
        </div>
      </div>

      <div className="rounded-md border border-border bg-card/40 p-4">
        <CandleChart
          ticker={asset.ticker}
          base={asset.price}
          className="h-[300px] w-full"
        />
      </div>

      <div className="rounded-md border border-border bg-card/40 p-5">
        <div className="mb-3 flex items-center justify-between">
          <h2 className="text-sm font-semibold uppercase tracking-widest">
            Fundamentos & Indicadores
          </h2>
          <span className="rounded border border-warning/40 bg-warning/10 px-2 py-0.5 font-mono text-[10px] uppercase text-warning">
            dados de exemplo
          </span>
        </div>
        <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
          <Stat label="P/L" value="7,8" />
          <Stat label="P/VP" value="1,1" />
          <Stat label="Div. Yield" value="12,4%" />
          <Stat label="ROE" value="26%" />
          <Stat label="Margem líq." value="18,2%" />
          <Stat label="Dív. líq./EBITDA" value="0,9x" />
          <Stat label="Beta" value="1,15" />
          <Stat label="Volatilidade 30d" value="24%" />
        </div>
        <p className="mt-3 text-[11px] text-muted-foreground">
          Estrutura pronta para receber fundamentos reais. Filtros por setor e
          indicador serão adicionados aqui.
        </p>
      </div>
    </div>
  );
}

function Stat({
  label,
  value,
  small,
}: {
  label: string;
  value: string;
  small?: boolean;
}) {
  return (
    <div>
      <div className="font-mono text-[10px] uppercase tracking-widest text-muted-foreground">
        {label}
      </div>
      <div className={cn("mt-0.5 font-mono font-semibold", small ? "text-xs" : "text-base")}>
        {value}
      </div>
    </div>
  );
}
