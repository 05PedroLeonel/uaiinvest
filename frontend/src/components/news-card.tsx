import { Link } from "@tanstack/react-router";
import {
  directionArrow,
  directionColor,
  timeAgo,
  type NewsCard as NewsCardType,
} from "@/lib/mock-data";

export function NewsCard({
  news,
  variant = "compact",
}: {
  news: NewsCardType;
  variant?: "compact" | "expanded";
}) {
  return (
    <Link
      to="/noticia/$id"
      params={{ id: news.id }}
      className="group block overflow-hidden rounded-md border border-border bg-card transition-colors hover:border-primary/40"
    >
      <div
        className={
          variant === "expanded"
            ? "aspect-[16/9] w-full overflow-hidden bg-muted"
            : "aspect-[16/9] w-full overflow-hidden bg-muted"
        }
      >
        <img
          src={news.image_url}
          alt=""
          className="h-full w-full object-cover opacity-90 transition-opacity group-hover:opacity-100"
          loading="lazy"
        />
      </div>
      <div className="space-y-2 p-3">
        <h3
          className={
            variant === "expanded"
              ? "text-base font-semibold leading-snug text-foreground"
              : "text-sm font-semibold leading-snug text-foreground"
          }
        >
          {news.headline}
        </h3>
        <p className="line-clamp-2 text-xs leading-relaxed text-muted-foreground">
          {news.summary}
        </p>
        <div className="flex flex-wrap gap-1.5 pt-1">
          {Object.entries(news.affected_markets).map(([k, v]) => (
            <span
              key={k}
              className={`inline-flex items-center gap-1 rounded border px-1.5 py-0.5 font-mono text-[10px] uppercase tracking-wide ${directionColor(
                v,
              )}`}
            >
              {k} {directionArrow(v)}
            </span>
          ))}
        </div>
        <div className="flex items-center justify-between pt-1 text-[10px] text-muted-foreground">
          <span>
            {timeAgo(news.created_at)} · {news.source}
          </span>
          <span className="font-mono">conf {news.confidence}%</span>
        </div>
      </div>
    </Link>
  );
}
