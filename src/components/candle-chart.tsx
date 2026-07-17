import { useMemo } from "react";

interface Candle {
  o: number;
  h: number;
  l: number;
  c: number;
}

function generateCandles(seed: number, base: number, count = 60): Candle[] {
  let s = seed;
  const rand = () => {
    s = (s * 9301 + 49297) % 233280;
    return s / 233280;
  };
  const out: Candle[] = [];
  let price = base;
  for (let i = 0; i < count; i++) {
    const o = price;
    const change = (rand() - 0.48) * base * 0.015;
    const c = Math.max(0.01, o + change);
    const h = Math.max(o, c) + rand() * base * 0.008;
    const l = Math.min(o, c) - rand() * base * 0.008;
    out.push({ o, h, l, c });
    price = c;
  }
  return out;
}

export function CandleChart({
  ticker,
  base,
  className,
}: {
  ticker: string;
  base: number;
  className?: string;
}) {
  const candles = useMemo(() => {
    const seed = ticker.split("").reduce((a, c) => a + c.charCodeAt(0), 0);
    return generateCandles(seed, base);
  }, [ticker, base]);

  const width = 800;
  const height = 320;
  const padding = { top: 12, right: 48, bottom: 24, left: 8 };
  const chartW = width - padding.left - padding.right;
  const chartH = height - padding.top - padding.bottom;

  const min = Math.min(...candles.map((c) => c.l));
  const max = Math.max(...candles.map((c) => c.h));
  const range = max - min || 1;
  const step = chartW / candles.length;
  const cw = step * 0.6;

  const y = (v: number) => padding.top + ((max - v) / range) * chartH;

  const gridLines = 5;
  const grid = Array.from({ length: gridLines }, (_, i) => {
    const v = min + (range * i) / (gridLines - 1);
    return { v, y: y(v) };
  });

  return (
    <svg
      viewBox={`0 0 ${width} ${height}`}
      className={className}
      preserveAspectRatio="none"
    >
      {grid.map((g, i) => (
        <g key={i}>
          <line
            x1={padding.left}
            x2={width - padding.right}
            y1={g.y}
            y2={g.y}
            stroke="#21262d"
            strokeDasharray="2 3"
          />
          <text
            x={width - padding.right + 6}
            y={g.y + 3}
            fill="#adbac7"
            fontSize="10"
            fontFamily="ui-monospace, monospace"
          >
            {g.v.toFixed(2)}
          </text>
        </g>
      ))}
      {candles.map((c, i) => {
        const x = padding.left + i * step + step / 2;
        const up = c.c >= c.o;
        const color = up ? "#5DCAA5" : "#E24B4A";
        const bodyTop = y(Math.max(c.o, c.c));
        const bodyBot = y(Math.min(c.o, c.c));
        return (
          <g key={i}>
            <line x1={x} x2={x} y1={y(c.h)} y2={y(c.l)} stroke={color} strokeWidth={1} />
            <rect
              x={x - cw / 2}
              y={bodyTop}
              width={cw}
              height={Math.max(1, bodyBot - bodyTop)}
              fill={color}
            />
          </g>
        );
      })}
    </svg>
  );
}
