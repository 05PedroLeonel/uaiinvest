import { useEffect, useRef, useState } from "react";
import { Send } from "lucide-react";
import { cn } from "@/lib/utils";
import type { ChatMessage } from "@/lib/mock-data";
import { MOCK_CHAT } from "@/lib/mock-data";

export function ChatPanel({
  variant = "compact",
  seedContext,
}: {
  variant?: "compact" | "full";
  seedContext?: string;
}) {
  const [messages, setMessages] = useState<ChatMessage[]>(() =>
    seedContext
      ? [
          {
            id: "seed",
            role: "assistant",
            content: seedContext,
            created_at: new Date().toISOString(),
          },
        ]
      : MOCK_CHAT,
  );
  const [input, setInput] = useState("");
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages]);

  function send(e: React.FormEvent) {
    e.preventDefault();
    const text = input.trim();
    if (!text) return;
    const userMsg: ChatMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content: text,
      created_at: new Date().toISOString(),
    };
    setMessages((m) => [...m, userMsg]);
    setInput("");
    setTimeout(() => {
      setMessages((m) => [
        ...m,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content:
            "Boa pergunta. Ainda estou conectando às fontes ao vivo — nesta versão de demonstração respondo com contexto genérico. Quando o backend estiver ligado, vou cruzar as notícias recentes com seu perfil para te dar uma leitura personalizada.",
          created_at: new Date().toISOString(),
        },
      ]);
    }, 700);
  }

  return (
    <div className={cn("flex h-full flex-col", variant === "compact" ? "min-h-[280px]" : "")}>
      <div
        ref={scrollRef}
        className="flex-1 space-y-3 overflow-y-auto px-4 py-4"
      >
        {messages.map((m) => (
          <div
            key={m.id}
            className={cn(
              "flex",
              m.role === "user" ? "justify-end" : "justify-start",
            )}
          >
            <div
              className={cn(
                "max-w-[85%] rounded-lg px-3 py-2 text-sm leading-relaxed",
                m.role === "user"
                  ? "bg-primary text-primary-foreground"
                  : "bg-muted text-foreground",
              )}
            >
              {m.content}
            </div>
          </div>
        ))}
      </div>
      <form
        onSubmit={send}
        className="flex items-center gap-2 border-t border-border bg-card/50 px-3 py-3"
      >
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Pergunte sobre o mercado…"
          className="flex-1 rounded-md border border-border bg-background px-3 py-2 text-sm outline-none placeholder:text-muted-foreground focus:border-primary/60"
        />
        <button
          type="submit"
          aria-label="Enviar"
          className="flex h-9 w-9 items-center justify-center rounded-md bg-primary text-primary-foreground transition-opacity hover:opacity-90 disabled:opacity-40"
          disabled={!input.trim()}
        >
          <Send className="h-4 w-4" />
        </button>
      </form>
      <p className="border-t border-border bg-background/50 px-3 py-1.5 text-[10px] text-muted-foreground">
        Ferramenta informacional. Não recomenda compra ou venda.
      </p>
    </div>
  );
}
