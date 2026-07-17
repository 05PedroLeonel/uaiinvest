import { createFileRoute } from "@tanstack/react-router";
import { CandleChart } from "@/components/candle-chart";
import { ChatPanel } from "@/components/chat-panel";
import { NewsCard } from "@/components/news-card";
import { MOCK_ASSETS, MOCK_NEWS } from "@/lib/mock-data";
import { cn } from "@/lib/utils";

export const Route = createFileRoute("/")({
  head: () => ({
    meta: [
      { title: "Dashboard · uAIInvest" },
      {
        name: "description",
        content:
          "Painel do trader: cotação, gráfico, chat com o Agente de Atendimento e feed do Agente de Pesquisa em tempo real.",
      },
    ],
  }),
  component: Dashboard,
});

function Dashboard() {
  const asset = MOCK_ASSETS.PETR4;
  const up = asset.change_percent >= 0;

  return (
    <div className="grid h-[calc(100vh-3rem)] grid-cols-1 lg:grid-cols-[minmax(0,1fr)_360px] xl:grid-cols-[minmax(0,1fr)_400px]">
      {/* Central column */}
      <div className="flex min-w-0 flex-col overflow-hidden">
        {/* Asset header */}
        <div className="flex items-baseline gap-4 border-b border-border px-6 py-4">
          <div className="flex items-baseline gap-3">
            <span className="font-mono text-2xl font-bold tracking-tight">
              {asset.ticker}
            </span>
            <span className="text-sm text-muted-foreground">{asset.name}</span>
          </div>
          <div className="ml-auto flex items-baseline gap-3">
            <span className="font-mono text-2xl font-semibold">
              R$ {asset.price.toFixed(2)}
            </span>
            <span
              className={cn(
                "font-mono text-sm font-medium",
                up ? "text-success" : "text-destructive",
              )}
            >
              {up ? "+" : ""}
              {asset.change_percent.toFixed(2)}%
            </span>
          </div>
          <span className="ml-4 rounded border border-border px-2 py-0.5 font-mono text-[10px] uppercase text-muted-foreground">
            cotação: BRApi
          </span>
        </div>

        {/* Chart */}
        <div className="border-b border-border bg-card/40 p-4">
          <CandleChart
            ticker={asset.ticker}
            base={asset.price}
            className="h-[280px] w-full"
          />
          <div className="mt-2 flex items-center justify-between text-[10px] font-mono uppercase tracking-widest text-muted-foreground">
            <span>Candles · 1D</span>
            <span>máx {asset.high.toFixed(2)} · mín {asset.low.toFixed(2)}</span>
          </div>
        </div>

        {/* Chat compact */}
        <div className="flex min-h-0 flex-1 flex-col">
          <div className="flex items-center gap-2 border-b border-border px-4 py-2">
            <span className="inline-flex h-2 w-2 rounded-full bg-success" />
            <span className="text-xs font-semibold uppercase tracking-widest">
              Agente de Atendimento
            </span>
            <span className="ml-auto font-mono text-[10px] text-muted-foreground">
              contexto: seu perfil + notícias 24h
            </span>
          </div>
          <div className="min-h-0 flex-1">
            <ChatPanel variant="compact" />
          </div>
        </div>
      </div>

      {/* Right feed */}
      <aside className="flex min-h-0 flex-col border-l border-border bg-card/30">
        <div className="flex items-center gap-2 border-b border-border px-4 py-3">
          <span className="inline-flex h-2 w-2 animate-pulse rounded-full bg-success" />
          <span className="text-xs font-semibold uppercase tracking-widest">
            Agente de Pesquisa
          </span>
          <span className="ml-auto font-mono text-[10px] text-muted-foreground">
            live feed
          </span>
        </div>
        <div className="min-h-0 flex-1 space-y-3 overflow-y-auto p-3">
          {MOCK_NEWS.map((n) => (
            <NewsCard key={n.id} news={n} variant="compact" />
          ))}
        </div>
      </aside>
    </div>
  );
}
