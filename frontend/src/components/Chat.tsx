"use client";

import React, { useMemo, useRef, useState } from "react";
import { Send, Bot, User, Loader2 } from "lucide-react";

type Role = "user" | "assistant";
type Msg = { role: Role; content: string };

const API_BASE = process.env.NEXT_PUBLIC_API_BASE ?? "http://localhost:8000";

function cx(...classes: Array<string | false | undefined>) {
  return classes.filter(Boolean).join(" ");
}

export default function Chat() {
  const [messages, setMessages] = useState<Msg[]>([
    {
      role: "assistant",
      content:
        "Oi! Pergunte algo 🙂\n\n• Se for matemática, eu uso a calculadora.\n• Se for sobre clima, eu consulto o Open‑Meteo.\n• Caso contrário, converso normalmente."
    }
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  const scrollerRef = useRef<HTMLDivElement | null>(null);

  const canSend = useMemo(() => input.trim().length > 0 && !loading, [input, loading]);

  function scrollToBottom() {
    requestAnimationFrame(() => {
      scrollerRef.current?.scrollTo({ top: scrollerRef.current.scrollHeight, behavior: "smooth" });
    });
  }

  async function send() {
    if (!canSend) return;

    const userText = input.trim();
    setInput("");
    setLoading(true);

    const nextMessages = [...messages, { role: "user", content: userText } as Msg];
    setMessages(nextMessages);
    scrollToBottom();

    // placeholder do assistant para ir preenchendo (stream)
    setMessages((prev) => [...prev, { role: "assistant", content: "" }]);
    scrollToBottom();

    // Mensagem inicial fixa que não deve ser enviada ao backend
    const INITIAL_GREETING = "Oi! Pergunte algo 🙂\n\n• Se for matemática, eu uso a calculadora.\n• Se for sobre clima, eu consulto o Open‑Meteo.\n• Caso contrário, converso normalmente.";

    try {
      const res = await fetch(`${API_BASE}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          messages: nextMessages
            .filter((m) => {
              // Filtra mensagens vazias e a mensagem inicial fixa
              if (m.content.trim().length === 0) return false;
              if (m.role === "assistant" && m.content.trim() === INITIAL_GREETING.trim()) return false;
              return true;
            })
            .map((m) => ({ role: m.role, content: m.content }))
        })
      });

      if (!res.ok || !res.body) {
        throw new Error(`HTTP ${res.status}`);
      }

      const reader = res.body.getReader();
      const decoder = new TextDecoder("utf-8");

      let assistantText = "";
      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        assistantText += decoder.decode(value, { stream: true });

        setMessages((prev) => {
          const copy = [...prev];
          const last = copy[copy.length - 1];
          if (last?.role === "assistant") {
            copy[copy.length - 1] = { ...last, content: assistantText };
          }
          return copy;
        });
        scrollToBottom();
      }
    } catch (e: any) {
      setMessages((prev) => {
        const copy = [...prev];
        copy[copy.length - 1] = {
          role: "assistant",
          content: `Ops, não consegui responder agora. (${String(e?.message ?? e)})`
        };
        return copy;
      });
    } finally {
      setLoading(false);
      scrollToBottom();
    }
  }

  return (
    <div className="h-screen w-screen flex flex-col bg-gradient-to-br from-zinc-950 via-zinc-900 to-zinc-950">
      {/* Header elegante e minimalista */}
      <div className="px-6 py-4 border-b border-zinc-800/50 bg-zinc-900/30 backdrop-blur-sm">
        <div className="flex items-center gap-3 max-w-7xl mx-auto">
          <div className="h-10 w-10 rounded-xl bg-gradient-to-br from-indigo-500/20 via-purple-500/20 to-pink-500/20 border border-zinc-800/50 flex items-center justify-center shadow-lg">
            <Bot className="h-5 w-5 text-indigo-400" />
          </div>
          <div className="flex-1 min-w-0">
            <h1 className="text-lg font-semibold text-zinc-100 tracking-tight">Assistente IA</h1>
            <p className="text-xs text-zinc-500 mt-0.5">
              desenvolvido por Leonardo Lopes
            </p>
          </div>
        </div>
      </div>

      {/* Área de mensagens com padding elegante */}
      <div 
        ref={scrollerRef} 
        className="flex-1 overflow-y-auto px-4 sm:px-6 lg:px-8 py-6 space-y-4"
        style={{ scrollbarGutter: "stable" }}
      >
        <div className="max-w-4xl mx-auto space-y-4">
          {messages.map((m, idx) => {
            const isUser = m.role === "user";
            return (
              <div 
                key={idx} 
                className={cx(
                  "flex gap-3 animate-in fade-in slide-in-from-bottom-2 duration-300",
                  isUser ? "justify-end" : "justify-start"
                )}
              >
                {!isUser && (
                  <div className="h-8 w-8 rounded-lg bg-gradient-to-br from-indigo-500/10 to-purple-500/10 border border-zinc-800/50 flex items-center justify-center flex-shrink-0 mt-1">
                    <Bot className="h-4 w-4 text-indigo-400" />
                  </div>
                )}
                <div
                  className={cx(
                    "rounded-2xl px-4 py-3 shadow-sm max-w-[85%] sm:max-w-[75%] transition-all",
                    isUser
                      ? "bg-gradient-to-br from-indigo-500/20 to-indigo-600/10 border border-indigo-500/20 text-zinc-100"
                      : "bg-zinc-900/50 border border-zinc-800/50 text-zinc-100 backdrop-blur-sm"
                  )}
                >
                  <div className="whitespace-pre-wrap text-sm leading-relaxed">
                    {m.content || (
                      <span className="inline-flex items-center gap-2 text-zinc-500">
                        <Loader2 className="h-3 w-3 animate-spin" />
                        Pensando...
                      </span>
                    )}
                  </div>
                </div>
                {isUser && (
                  <div className="h-8 w-8 rounded-lg bg-gradient-to-br from-zinc-800/50 to-zinc-700/50 border border-zinc-800/50 flex items-center justify-center flex-shrink-0 mt-1">
                    <User className="h-4 w-4 text-zinc-400" />
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {/* Input area elegante e fixa */}
      <div className="border-t border-zinc-800/50 bg-zinc-900/30 backdrop-blur-sm px-4 sm:px-6 lg:px-8 py-4">
        <div className="max-w-4xl mx-auto">
          <div className="flex gap-3 items-end">
            <div className="flex-1 relative">
              <input
                className="w-full rounded-xl bg-zinc-950/50 border border-zinc-800/50 px-4 py-3 text-sm text-zinc-100 placeholder-zinc-500 outline-none focus:border-indigo-500/50 focus:ring-2 focus:ring-indigo-500/20 transition-all disabled:opacity-50"
                placeholder="Digite sua mensagem..."
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" && !e.shiftKey) {
                    e.preventDefault();
                    send();
                  }
                }}
                disabled={loading}
              />
            </div>
            <button
              className={cx(
                "rounded-xl px-5 py-3 border text-sm font-medium flex items-center gap-2 transition-all flex-shrink-0",
                canSend
                  ? "bg-gradient-to-r from-indigo-500 to-purple-500 text-white border-transparent hover:from-indigo-600 hover:to-purple-600 shadow-lg shadow-indigo-500/20"
                  : "bg-zinc-800/30 text-zinc-500 border-zinc-800/50 cursor-not-allowed"
              )}
              onClick={send}
              disabled={!canSend}
            >
              {loading ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Send className="h-4 w-4" />
              )}
              <span className="hidden sm:inline">Enviar</span>
            </button>
          </div>
          <p className="mt-2 text-[10px] text-zinc-600 text-center">
            Enter para enviar • Shift+Enter para nova linha
          </p>
        </div>
      </div>
    </div>
  );
}
