// Mock data for uAIInvest — mirrors the shape the real backend will return.

export type Direction = "positivo" | "negativo" | "neutro" | "ambiguo";

export interface NewsCard {
  id: string;
  headline: string;
  image_url: string;
  summary: string;
  affected_markets: Record<string, Direction>;
  confidence: number;
  contextual_reading: string;
  alternative_scenarios: string[];
  affected_tickers: string[];
  source: string;
  source_url: string;
  created_at: string;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  created_at: string;
}

export interface UserProfile {
  tickers: string[];
  sectors: string[];
  style: string;
  horizon: string;
  markets: string[];
}

export interface Asset {
  ticker: string;
  name: string;
  price: number;
  change_percent: number;
  high: number;
  low: number;
  volume: number;
}

export const MOCK_NEWS: NewsCard[] = [
  {
    id: "n1",
    headline: "Petróleo sobe 3% após corte de produção da OPEP+",
    image_url:
      "https://images.unsplash.com/photo-1518623489648-a173ef7824f3?w=1200&q=70",
    summary:
      "Arábia Saudita e Rússia sinalizam extensão de cortes voluntários até o segundo trimestre, apertando a oferta global num momento de estoques já baixos nos EUA.",
    affected_markets: { PETR4: "positivo", commodities: "positivo", dolar: "ambiguo" },
    confidence: 78,
    contextual_reading:
      "O movimento reforça a tese de oferta apertada no curto prazo. Empresas do setor de óleo & gás listadas na B3 tendem a reagir positivamente, com destaque para Petrobras. O câmbio fica ambíguo: alta do petróleo melhora a balança comercial (positivo pro real), mas eleva risco inflacionário global (negativo).",
    alternative_scenarios: [
      "Se dados de demanda da China vierem fracos amanhã, o efeito de oferta perde força.",
      "Uma sinalização hawkish do Fed pode dominar o câmbio e neutralizar o efeito positivo em PETR4 via dólar.",
    ],
    affected_tickers: ["PETR4", "PRIO3", "RRRP3"],
    source: "InfoMoney",
    source_url: "#",
    created_at: new Date(Date.now() - 2 * 60 * 1000).toISOString(),
  },
  {
    id: "n2",
    headline: "Copom mantém Selic em 10,50% e adota tom mais cauteloso",
    image_url:
      "https://images.unsplash.com/photo-1554224155-6726b3ff858f?w=1200&q=70",
    summary:
      "Comitê tira do comunicado a sinalização de novos cortes e cita fiscal doméstico como fonte crescente de risco para a convergência da inflação.",
    affected_markets: { IBOV: "negativo", juros: "positivo", dolar: "negativo" },
    confidence: 82,
    contextual_reading:
      "Tom mais duro que o esperado. Curva de juros deve abrir, pressionando bolsa e ações de crescimento. Bancos tendem a se sair melhor. Real pode ganhar força no curtíssimo prazo pelo diferencial de juros.",
    alternative_scenarios: [
      "Se a ata (semana que vem) diluir o tom, parte do movimento se reverte.",
      "Piora fiscal adicional pode dominar e enfraquecer o real mesmo com juro alto.",
    ],
    affected_tickers: ["IBOV", "BBAS3", "ITUB4"],
    source: "Valor Econômico",
    source_url: "#",
    created_at: new Date(Date.now() - 18 * 60 * 1000).toISOString(),
  },
  {
    id: "n3",
    headline: "Vale reporta produção de minério acima do consenso no trimestre",
    image_url:
      "https://images.unsplash.com/photo-1605902711622-cfb43c4437b5?w=1200&q=70",
    summary:
      "Produção de 89 Mt superou projeção de 85 Mt. Guidance anual mantido, mas custo caixa C1 veio pressionado por câmbio.",
    affected_markets: { VALE3: "positivo", commodities: "neutro" },
    confidence: 65,
    contextual_reading:
      "Boa notícia operacional, mas o mercado já vinha precificando trimestre forte. Reação depende do preço do minério em Qingdao nas próximas sessões.",
    alternative_scenarios: [
      "Se o minério cair abaixo de US$ 100/t, o efeito positivo do volume some.",
    ],
    affected_tickers: ["VALE3"],
    source: "Broadcast",
    source_url: "#",
    created_at: new Date(Date.now() - 47 * 60 * 1000).toISOString(),
  },
  {
    id: "n4",
    headline: "Payroll dos EUA vem forte e reduz apostas em corte do Fed em março",
    image_url:
      "https://images.unsplash.com/photo-1526304640581-d334cdbbf45e?w=1200&q=70",
    summary:
      "Criação de 275 mil vagas contra 200 mil esperados. Salário médio acelera. Treasuries de 10 anos sobem 8 bps.",
    affected_markets: { dolar: "positivo", IBOV: "negativo", juros: "positivo" },
    confidence: 74,
    contextual_reading:
      "Dado hawkish para o Fed. DXY tende a se fortalecer, pressionando emergentes. B3 sofre por fluxo estrangeiro e por juros longos.",
    alternative_scenarios: [
      "Revisões negativas dos meses anteriores nos próximos releases podem inverter a leitura.",
    ],
    affected_tickers: ["IBOV", "DOLFUT"],
    source: "Reuters",
    source_url: "#",
    created_at: new Date(Date.now() - 2 * 60 * 60 * 1000).toISOString(),
  },
  {
    id: "n5",
    headline: "Governo anuncia novo pacote de estímulo para setor automotivo",
    image_url:
      "https://images.unsplash.com/photo-1503376780353-7e6692767b70?w=1200&q=70",
    summary:
      "Isenção parcial de IPI para veículos populares e linha de crédito subsidiada. Impacto fiscal estimado em R$ 4 bi.",
    affected_markets: { juros: "negativo", IBOV: "ambiguo" },
    confidence: 58,
    contextual_reading:
      "Positivo pontual para montadoras e cadeia (autopeças, siderurgia), mas piora percepção fiscal — pressiona juros longos.",
    alternative_scenarios: [
      "Se o pacote vier com compensação fiscal crível, o efeito nos juros se dissipa.",
    ],
    affected_tickers: ["RANI3", "TUPY3", "MYPK3"],
    source: "Folha de S.Paulo",
    source_url: "#",
    created_at: new Date(Date.now() - 4 * 60 * 60 * 1000).toISOString(),
  },
  {
    id: "n6",
    headline: "China anuncia novo pacote de estímulo para setor imobiliário",
    image_url:
      "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?w=1200&q=70",
    summary:
      "PBoC reduz compulsório e libera linhas para incorporadoras. Minério reage em alta em Dalian.",
    affected_markets: { VALE3: "positivo", commodities: "positivo" },
    confidence: 70,
    contextual_reading:
      "Demanda por minério ganha suporte no curto prazo. Vale e siderúrgicas tendem a se beneficiar.",
    alternative_scenarios: [
      "Se dados de vendas de imóveis na China continuarem fracos, o efeito é apenas técnico.",
    ],
    affected_tickers: ["VALE3", "CSNA3", "GGBR4"],
    source: "Bloomberg",
    source_url: "#",
    created_at: new Date(Date.now() - 7 * 60 * 60 * 1000).toISOString(),
  },
];

export const MOCK_CHAT: ChatMessage[] = [
  {
    id: "m1",
    role: "assistant",
    content:
      "Bom dia. Vi que você acompanha PETR4 e VALE3. Hoje temos duas notícias relevantes para o seu perfil: corte da OPEP+ (positivo para PETR4) e produção da Vale acima do consenso. Quer que eu detalhe alguma?",
    created_at: new Date(Date.now() - 30 * 60 * 1000).toISOString(),
  },
  {
    id: "m2",
    role: "user",
    content: "Por que o dólar está ambíguo com o petróleo subindo?",
    created_at: new Date(Date.now() - 28 * 60 * 1000).toISOString(),
  },
  {
    id: "m3",
    role: "assistant",
    content:
      "Boa pergunta. Petróleo em alta ajuda a balança comercial brasileira (exportamos mais em dólar), o que tende a fortalecer o real. Por outro lado, energia mais cara pressiona inflação global, o que costuma fortalecer o dólar como refúgio e adiar cortes de juros nos EUA. O saldo depende de qual força domina — nas últimas semanas, o canal inflação tem pesado mais.",
    created_at: new Date(Date.now() - 27 * 60 * 1000).toISOString(),
  },
];

export const MOCK_PROFILE: UserProfile = {
  tickers: ["PETR4", "VALE3", "IBOV"],
  sectors: ["commodities", "cambio", "macro_brasil"],
  style: "swing_trade",
  horizon: "dias_semanas",
  markets: ["B3", "EUA"],
};

export const MOCK_ASSETS: Record<string, Asset> = {
  PETR4: {
    ticker: "PETR4",
    name: "Petrobras PN",
    price: 38.42,
    change_percent: 1.24,
    high: 38.9,
    low: 37.8,
    volume: 45_000_000,
  },
  VALE3: {
    ticker: "VALE3",
    name: "Vale ON",
    price: 62.18,
    change_percent: -0.87,
    high: 63.1,
    low: 61.95,
    volume: 32_400_000,
  },
  IBOV: {
    ticker: "IBOV",
    name: "Ibovespa",
    price: 128_450,
    change_percent: -0.42,
    high: 129_100,
    low: 128_020,
    volume: 0,
  },
  ITUB4: {
    ticker: "ITUB4",
    name: "Itaú Unibanco PN",
    price: 33.71,
    change_percent: 0.35,
    high: 33.95,
    low: 33.4,
    volume: 22_800_000,
  },
};

export const SECTORS = [
  { id: "commodities", label: "Commodities" },
  { id: "cambio", label: "Câmbio" },
  { id: "tecnologia", label: "Tecnologia" },
  { id: "bancos", label: "Bancos" },
  { id: "macro_brasil", label: "Macro Brasil" },
  { id: "eua", label: "Mercado americano" },
  { id: "cripto", label: "Cripto" },
];

export const STYLES = [
  { id: "day_trade", label: "Day trade" },
  { id: "swing_trade", label: "Swing trade" },
  { id: "position", label: "Position" },
  { id: "longo_prazo", label: "Longo prazo" },
];

export const HORIZONS = [
  { id: "intraday", label: "Intraday" },
  { id: "dias_semanas", label: "Dias a semanas" },
  { id: "meses", label: "Meses" },
  { id: "anos", label: "Anos" },
];

export const MARKETS = [
  { id: "B3", label: "Brasil (B3)" },
  { id: "EUA", label: "EUA (S&P/Nasdaq)" },
  { id: "cripto", label: "Cripto" },
];

export function directionColor(dir: Direction): string {
  switch (dir) {
    case "positivo":
      return "text-success border-success/40 bg-success/10";
    case "negativo":
      return "text-destructive border-destructive/40 bg-destructive/10";
    case "ambiguo":
      return "text-warning border-warning/40 bg-warning/10";
    default:
      return "text-primary border-primary/40 bg-primary/10";
  }
}

export function directionArrow(dir: Direction): string {
  switch (dir) {
    case "positivo":
      return "↑";
    case "negativo":
      return "↓";
    case "ambiguo":
      return "?";
    default:
      return "→";
  }
}

export function timeAgo(iso: string): string {
  const s = Math.floor((Date.now() - new Date(iso).getTime()) / 1000);
  if (s < 60) return `há ${s}s`;
  const m = Math.floor(s / 60);
  if (m < 60) return `há ${m} min`;
  const h = Math.floor(m / 60);
  if (h < 24) return `há ${h}h`;
  const d = Math.floor(h / 24);
  return `há ${d}d`;
}
