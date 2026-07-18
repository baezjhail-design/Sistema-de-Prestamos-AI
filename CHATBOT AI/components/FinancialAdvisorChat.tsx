"use client";

import { ChangeEvent, KeyboardEvent, useMemo, useState } from "react";

type ChatMessage = {
  id: string;
  role: "user" | "assistant";
  content: string;
};

type StreamPayload = {
  type: "delta" | "done" | "error";
  content: string;
};

export function FinancialAdvisorChat({ userId }: { userId: string }) {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: crypto.randomUUID(),
      role: "assistant",
      content: "Hola, soy tu Consejero Financiero de PrestaFast. Estoy aquí para darte respuestas claras y útiles sobre préstamos, pagos y finanzas personales. Dime qué necesitas y te responderé con pasos prácticos.",
    },
  ]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  const sendMessage = async () => {
    const trimmed = input.trim();
    if (!trimmed || isLoading) return;

    const userMessage: ChatMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content: trimmed,
    };

    const assistantMessage: ChatMessage = {
      id: crypto.randomUUID(),
      role: "assistant",
      content: "",
    };

    setMessages((prev: ChatMessage[]) => [...prev, userMessage, assistantMessage]);
    setInput("");
    setIsLoading(true);

    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({
          userId,
          message: trimmed,
          loanContext: {
            amountBand: "medio",
            paymentStatus: "al día",
            paymentHistory: "regular",
          },
        }),
      });

      if (!response.ok) {
        const errorBody = await response.text();
        let errorMessage = "No se pudo obtener respuesta del asistente.";
        try {
          const json = JSON.parse(errorBody);
          errorMessage = json.error || errorMessage;
        } catch {}
        throw new Error(errorMessage);
      }

      if (!response.body) throw new Error("No stream available");

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const parts = buffer.split("\n\n");
        buffer = parts.pop() ?? "";

        for (const part of parts) {
          if (!part.startsWith("data:")) continue;
          const raw = part.replace(/^data:\s*/, "").trim();
          if (!raw || raw === "[DONE]") continue;

          const payload = JSON.parse(raw);

          if (payload.type === "error") {
            throw new Error(payload.content || "Error en el asistente.");
          }

          if (payload.type === "delta") {
            setMessages((prev) =>
              prev.map((msg) => (msg.id === assistantMessage.id ? { ...msg, content: msg.content + payload.content } : msg))
            );
          }
        }
      }

      const finalBuffer = decoder.decode();
      if (finalBuffer) {
        const parts = finalBuffer.split("\n\n");
        for (const part of parts) {
          if (!part.startsWith("data:")) continue;
          const raw = part.replace(/^data:\s*/, "").trim();
          if (!raw || raw === "[DONE]") continue;
          const payload = JSON.parse(raw);
          if (payload.type === "error") {
            throw new Error(payload.content || "Error en el asistente.");
          }
          if (payload.type === "delta") {
            setMessages((prev) =>
              prev.map((msg) => (msg.id === assistantMessage.id ? { ...msg, content: msg.content + payload.content } : msg))
            );
          }
        }
      }
      const latest = messages.find((msg) => msg.id === assistantMessage.id);
      if (latest?.content === "") {
        setMessages((prev) =>
          prev.map((msg) =>
            msg.id === assistantMessage.id
              ? { ...msg, content: "No se recibió respuesta del asistente. Intenta de nuevo." }
              : msg
          )
        );
      }
    } catch (error) {
      setMessages((prev: ChatMessage[]) =>
        prev.map((msg) =>
          msg.id === assistantMessage.id
            ? { ...msg, content: "El asistente está muy solicitado ahora mismo, intenta en un momento." }
            : msg
        )
      );
    } finally {
      setIsLoading(false);
    }
  };

  const messageList = useMemo(() => messages, [messages]);

  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
      <div className="mb-4 space-y-3">
        {messageList.map((msg) => (
          <div key={msg.id} className={`rounded-xl p-3 ${msg.role === "assistant" ? "bg-slate-50" : "bg-blue-50"}`}>
            <div className="text-xs uppercase tracking-wide text-slate-500">{msg.role === "assistant" ? "Consejero" : "Tú"}</div>
            <div className="mt-1 whitespace-pre-wrap text-sm text-slate-700">{msg.content}</div>
          </div>
        ))}
      </div>

      <div className="flex gap-2">
        <input
          value={input}
          onChange={(e: ChangeEvent<HTMLInputElement>) => setInput(e.target.value)}
          onKeyDown={(e: KeyboardEvent<HTMLInputElement>) => e.key === "Enter" && sendMessage()}
          placeholder="Escribe tu pregunta financiera..."
          className="flex-1 rounded-xl border border-slate-300 px-3 py-2 outline-none focus:border-blue-500"
        />
        <button
          onClick={sendMessage}
          disabled={isLoading}
          className="rounded-xl bg-blue-600 px-4 py-2 text-sm font-medium text-white disabled:cursor-not-allowed disabled:opacity-60"
        >
          {isLoading ? "Pensando..." : "Enviar"}
        </button>
      </div>
    </div>
  );
}
