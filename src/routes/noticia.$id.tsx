import { createFileRoute, Link, useRouter } from "@tanstack/react-router";
import { ArrowLeft, ExternalLink, MessagesSquare } from "lucide-react";
import {
  MOCK_NEWS,
  directionArrow,
  directionColor,
  timeAgo,
} from "@/lib/mock-data";

export const Route = createFileRoute("/noticia/$id")({
  head: ({ params }) => {
    const n = MOCK_NEWS.find((x) => x.id === params.id);
    return {
      meta: [
        { title: n ? `${n.headline} · uAIInvest` : "Notícia · uAIInvest" },
        {
          name: "description",
          content: n?.summary ?? "Interpretação de mercado do Agente de Pesquisa.",
        },
      ],
    };
  },
  notFoundComponent: () => (
    <div className="p-8 text-sm text-muted-foreground">Notícia não encontrada.</div>
  ),
  component: NoticiaPage,
});

function NoticiaPage() {
  const { id } = Route.useParams();
  const router = useRouter();
  const news = MOCK_NEWS.find((n) => n.id === id);
  if (!news) return null;

  return (
    <article className="mx-auto max-w-4xl p-6">
      <button
        onClick={() => router.history.back()}
        className="mb-4 inline-flex items-center gap-1.5 text-xs text-muted-foreground transition-colors hover:text-foreground"
      >
        <ArrowLeft className="h-3.5 w-3.5" /> Voltar
      </button>

      <div className="overflow-hidden rounded-lg border border-border">
        <img src={news.image_url} alt="" className="aspect-[21/9] w-full object-cover" />
      </div>

      <header className="mt-5">
        <div className="flex items-center gap-2 text-[11px] text-muted-foreground">
          <span>{timeAgo(news.created_at)}</span>
          <span>·</span>
          <span>{news.source}</span>
          <span className="ml-auto rounded border border-primary/40 bg-primary/10 px-2 py-0.5 font-mono text-[10px] uppercase text-primary">
            confiança {news.confidence}%
          </span>
        </div>
        <h1 className="mt-2 text-2xl font-bold leading-tight tracking-tight sm:text-3xl">
          {news.headline}
        </h1>
      </header>

      <section className="mt-6 rounded-md border border-border bg-card/40 p-4">
        <h2 className="font-mono text-[10px] uppercase tracking-widest text-muted-foreground">
          Mercados afetados
        </h2>
        <div className="mt-2 flex flex-wrap gap-2">
          {Object.entries(news.affected_markets).map(([k, v]) => (
            <span
              key={k}
              className={`inline-flex items-center gap-1.5 rounded border px-2 py-1 font-mono text-xs ${directionColor(v)}`}
            >
              <span className="font-semibold">{k}</span>
              <span>{directionArrow(v)}</span>
              <span className="opacity-70">{v}</span>
            </span>
          ))}
        </div>
      </section>

      <section className="mt-6 space-y-2">
        <h2 className="font-mono text-[10px] uppercase tracking-widest text-muted-foreground">
          Leitura contextual
        </h2>
        <p className="text-[15px] leading-relaxed text-foreground">
          {news.contextual_reading}
        </p>
      </section>

      <section className="mt-6 space-y-2">
        <h2 className="font-mono text-[10px] uppercase tracking-widest text-muted-foreground">
          Cenários alternativos
        </h2>
        <ul className="space-y-1.5 text-sm leading-relaxed">
          {news.alternative_scenarios.map((s, i) => (
            <li
              key={i}
              className="rounded border border-border bg-card/40 px-3 py-2 text-muted-foreground"
            >
              <span className="mr-2 font-mono text-[10px] text-primary">
                #{i + 1}
              </span>
              {s}
            </li>
          ))}
        </ul>
      </section>

      <section className="mt-6">
        <h2 className="font-mono text-[10px] uppercase tracking-widest text-muted-foreground">
          Ativos do seu perfil impactados
        </h2>
        <div className="mt-2 flex flex-wrap gap-2">
          {news.affected_tickers.map((t) => (
            <span
              key={t}
              className="rounded border border-border bg-muted px-2 py-1 font-mono text-xs"
            >
              {t}
            </span>
          ))}
        </div>
      </section>

      <div className="mt-8 flex flex-wrap items-center gap-3 border-t border-border pt-6">
        <Link
          to="/atendimento"
          className="inline-flex items-center gap-2 rounded-md bg-primary px-4 py-2 text-sm font-medium text-primary-foreground transition-opacity hover:opacity-90"
        >
          <MessagesSquare className="h-4 w-4" />
          Perguntar ao Atendimento sobre esta notícia
        </Link>
        <a
          href={news.source_url}
          className="inline-flex items-center gap-1.5 text-xs text-muted-foreground transition-colors hover:text-foreground"
        >
          <ExternalLink className="h-3.5 w-3.5" />
          Fonte original ({news.source})
        </a>
      </div>

      <p className="mt-6 text-[11px] text-muted-foreground">
        Esta interpretação descreve possíveis reações de mercado. Não é
        recomendação de compra ou venda.
      </p>
    </article>
  );
}
