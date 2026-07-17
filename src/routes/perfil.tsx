import { useState } from "react";
import { createFileRoute } from "@tanstack/react-router";
import { X, Plus, Check } from "lucide-react";
import {
  HORIZONS,
  MARKETS,
  MOCK_PROFILE,
  SECTORS,
  STYLES,
} from "@/lib/mock-data";
import { cn } from "@/lib/utils";

export const Route = createFileRoute("/perfil")({
  head: () => ({
    meta: [
      { title: "Meu perfil · uAIInvest" },
      {
        name: "description",
        content:
          "Cadastre ativos, setores, estilo e horizonte. Personaliza a leitura dos agentes de IA. Não é carteira — não representa dinheiro investido.",
      },
    ],
  }),
  component: PerfilPage,
});

function PerfilPage() {
  const [tickers, setTickers] = useState(MOCK_PROFILE.tickers);
  const [ticker, setTicker] = useState("");
  const [sectors, setSectors] = useState<string[]>(MOCK_PROFILE.sectors);
  const [style, setStyle] = useState(MOCK_PROFILE.style);
  const [horizon, setHorizon] = useState(MOCK_PROFILE.horizon);
  const [markets, setMarkets] = useState<string[]>(MOCK_PROFILE.markets);
  const [saved, setSaved] = useState(false);

  function addTicker(e: React.FormEvent) {
    e.preventDefault();
    const t = ticker.trim().toUpperCase();
    if (t && !tickers.includes(t)) setTickers([...tickers, t]);
    setTicker("");
  }
  function toggle(list: string[], set: (v: string[]) => void, id: string) {
    set(list.includes(id) ? list.filter((x) => x !== id) : [...list, id]);
  }

  return (
    <div className="mx-auto max-w-3xl p-6">
      <h1 className="text-xl font-semibold tracking-tight">Meu perfil</h1>
      <div className="mt-2 rounded-md border border-primary/30 bg-primary/5 p-3 text-xs leading-relaxed text-muted-foreground">
        Essas informações personalizam a inteligência dos agentes. <b className="text-foreground">Não é uma carteira</b> e não representa dinheiro investido — o uAIInvest é informacional.
      </div>

      <div className="mt-6 space-y-6">
        <Section title="Ativos que acompanha">
          <form onSubmit={addTicker} className="flex gap-2">
            <input
              value={ticker}
              onChange={(e) => setTicker(e.target.value)}
              placeholder="Ex: PETR4"
              className="flex-1 rounded-md border border-border bg-background px-3 py-2 font-mono text-sm outline-none placeholder:text-muted-foreground focus:border-primary/60"
            />
            <button
              type="submit"
              className="inline-flex items-center gap-1 rounded-md bg-primary px-3 py-2 text-sm font-medium text-primary-foreground transition-opacity hover:opacity-90"
            >
              <Plus className="h-4 w-4" /> Adicionar
            </button>
          </form>
          <div className="mt-3 flex flex-wrap gap-2">
            {tickers.length === 0 && (
              <span className="text-xs text-muted-foreground">Nenhum ativo ainda.</span>
            )}
            {tickers.map((t) => (
              <span
                key={t}
                className="inline-flex items-center gap-1 rounded-full border border-border bg-muted px-3 py-1 font-mono text-xs"
              >
                {t}
                <button
                  type="button"
                  onClick={() => setTickers(tickers.filter((x) => x !== t))}
                  className="ml-1 rounded-full text-muted-foreground hover:text-destructive"
                  aria-label={`Remover ${t}`}
                >
                  <X className="h-3 w-3" />
                </button>
              </span>
            ))}
          </div>
        </Section>

        <Section title="Setores e temas de interesse">
          <div className="flex flex-wrap gap-2">
            {SECTORS.map((s) => (
              <Chip
                key={s.id}
                active={sectors.includes(s.id)}
                onClick={() => toggle(sectors, setSectors, s.id)}
              >
                {s.label}
              </Chip>
            ))}
          </div>
        </Section>

        <Section title="Estilo de operação">
          <div className="flex flex-wrap gap-2">
            {STYLES.map((s) => (
              <Chip key={s.id} active={style === s.id} onClick={() => setStyle(s.id)}>
                {s.label}
              </Chip>
            ))}
          </div>
        </Section>

        <Section title="Horizonte de tempo">
          <div className="flex flex-wrap gap-2">
            {HORIZONS.map((h) => (
              <Chip key={h.id} active={horizon === h.id} onClick={() => setHorizon(h.id)}>
                {h.label}
              </Chip>
            ))}
          </div>
        </Section>

        <Section title="Mercados que acompanha">
          <div className="flex flex-wrap gap-2">
            {MARKETS.map((m) => (
              <Chip
                key={m.id}
                active={markets.includes(m.id)}
                onClick={() => toggle(markets, setMarkets, m.id)}
              >
                {m.label}
              </Chip>
            ))}
          </div>
        </Section>

        <div className="flex items-center gap-3 border-t border-border pt-4">
          <button
            onClick={() => {
              setSaved(true);
              setTimeout(() => setSaved(false), 2500);
            }}
            className="inline-flex items-center gap-2 rounded-md bg-primary px-5 py-2 text-sm font-semibold text-primary-foreground transition-opacity hover:opacity-90"
          >
            Salvar perfil
          </button>
          {saved && (
            <span className="inline-flex items-center gap-1 text-xs text-success">
              <Check className="h-3.5 w-3.5" /> Perfil salvo (mock)
            </span>
          )}
        </div>
      </div>
    </div>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="rounded-md border border-border bg-card/40 p-4">
      <h2 className="mb-3 font-mono text-[10px] uppercase tracking-widest text-muted-foreground">
        {title}
      </h2>
      {children}
    </section>
  );
}

function Chip({
  active,
  onClick,
  children,
}: {
  active: boolean;
  onClick: () => void;
  children: React.ReactNode;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={cn(
        "rounded-full border px-3 py-1 text-xs transition-colors",
        active
          ? "border-primary bg-primary/15 text-primary"
          : "border-border bg-background text-muted-foreground hover:text-foreground",
      )}
    >
      {children}
    </button>
  );
}
