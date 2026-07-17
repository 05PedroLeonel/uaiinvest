import { createFileRoute } from "@tanstack/react-router";
import { ChatPanel } from "@/components/chat-panel";

export const Route = createFileRoute("/atendimento")({
  head: () => ({
    meta: [
      { title: "Atendimento · uAIInvest" },
      {
        name: "description",
        content:
          "Chat em tela cheia com o Agente de Atendimento — respostas contextuais baseadas no seu perfil e nas notícias mais recentes.",
      },
    ],
  }),
  component: AtendimentoPage,
});

function AtendimentoPage() {
  return (
    <div className="mx-auto flex h-[calc(100vh-3rem)] w-full max-w-3xl flex-col">
      <header className="flex items-center gap-2 border-b border-border px-6 py-4">
        <span className="inline-flex h-2 w-2 rounded-full bg-success" />
        <div>
          <h1 className="text-sm font-semibold uppercase tracking-widest">
            Agente de Atendimento
          </h1>
          <p className="text-[11px] text-muted-foreground">
            Contexto: seu perfil + notícias das últimas 24h · fala de reações,
            nunca de comprar/vender
          </p>
        </div>
      </header>
      <div className="min-h-0 flex-1">
        <ChatPanel variant="full" />
      </div>
    </div>
  );
}
