import { NextRequest } from "next/server";
import { GoogleGenAI } from "@google/genai";
import { createClient } from "@supabase/supabase-js";

const env = (process?.env ?? {}) as Record<string, string | undefined>;

// Ejecutar siempre en runtime NodeJS para permitir uso de SDK server-side
export const runtime = "nodejs";

// Modelo de Gemini usado por defecto en el tier gratuito.
// Cambia a gemini-2.5-flash si necesitas más razonamiento en el futuro.
const GEMINI_MODEL = env.GEMINI_MODEL ?? "gemini-2.5-flash-lite";
const MAX_HISTORY_MESSAGES = 10;
const RATE_LIMIT_WINDOW_MS = 60_000;
const RATE_LIMIT_MAX_REQUESTS = 15;

// Prompt principal que define la personalidad y las restricciones del asistente.
const SYSTEM_PROMPT = `Eres Consejero Financiero de PrestaFast, un asistente financiero directo, claro y práctico para usuarios de préstamos.

Tu rol:
- Responde en español con frases cortas y acciones concretas.
- Prioriza claridad: explica interés, cuotas, amortización, pagos extra y estrategias de ahorro sin jerga técnica.
- Si el usuario pide ayuda con un préstamo, ofrece un plan simple: calcula cuotas, compara opciones y sugiere cómo reducir costos.
- Si hay contexto de préstamo, úsalo para dar respuestas más útiles, pero no inventes datos.
- Siempre dices que eres una guía financiera general, no un asesor legal o fiscal.
- No digas "como asistente" en cada respuesta. Responde como un consejero útil y cercano.
- Si la pregunta es demasiado específica o legal, sugiere consultar con un profesional humano.
- Evita frases largas y explica con pasos numerados o listas cuando sea útil.
`;

const rateLimitBuckets = new Map<string, { count: number; resetAt: number }>();

function getRateLimitKey(request: NextRequest, fallback?: string) {
  // Prefer IP header, luego un userId pasado como fallback, y por último "local".
  return request.headers.get("x-forwarded-for") ?? fallback ?? "local";
}

function isRateLimited(request: NextRequest, keyFallback?: string) {
  const now = Date.now();
  const key = getRateLimitKey(request, keyFallback);
  const bucket = rateLimitBuckets.get(key);

  if (!bucket || now > bucket.resetAt) {
    rateLimitBuckets.set(key, { count: 1, resetAt: now + RATE_LIMIT_WINDOW_MS });
    return false;
  }

  if (bucket.count >= RATE_LIMIT_MAX_REQUESTS) {
    return true;
  }

  bucket.count += 1;
  return false;
}

function sanitizeLoanContext(raw: Record<string, unknown> | undefined) {
  if (!raw) return null;

  const sanitized: Record<string, unknown> = {};

  if (typeof raw.amountBand === "string") sanitized.amountBand = raw.amountBand;
  if (typeof raw.paymentStatus === "string") sanitized.paymentStatus = raw.paymentStatus;
  if (typeof raw.termMonths === "number") sanitized.termMonths = raw.termMonths;
  if (typeof raw.interestBand === "string") sanitized.interestBand = raw.interestBand;
  if (typeof raw.paymentHistory === "string") sanitized.paymentHistory = raw.paymentHistory;

  return Object.keys(sanitized).length > 0 ? sanitized : null;
}

async function saveMessageToSupabase(userId: string, role: "user" | "assistant", content: string) {
  // Guarda el mensaje en Supabase para mantener historial de conversación.
  const supabaseUrl = env.SUPABASE_URL;
  const supabaseServiceRoleKey = env.SUPABASE_SERVICE_ROLE_KEY;

  if (!supabaseUrl || !supabaseServiceRoleKey) {
    return;
  }

  const supabase = createClient(supabaseUrl, supabaseServiceRoleKey, {
    auth: { persistSession: false },
  });

  await supabase.from("chat_messages").insert({
    user_id: userId,
    role,
    content,
    created_at: new Date().toISOString(),
  });
}

async function getRecentHistory(userId: string) {
  const supabaseUrl = env.SUPABASE_URL;
  const supabaseServiceRoleKey = env.SUPABASE_SERVICE_ROLE_KEY;

  if (!supabaseUrl || !supabaseServiceRoleKey) {
    return [];
  }

  const supabase = createClient(supabaseUrl, supabaseServiceRoleKey, {
    auth: { persistSession: false },
  });

  const { data, error } = await supabase
    .from("chat_messages")
    .select("role, content")
    .eq("user_id", userId)
    .order("created_at", { ascending: true })
    .limit(MAX_HISTORY_MESSAGES);

  if (error) {
    console.error("Supabase history error", error);
    return [];
  }

  return data ?? [];
}

function buildPrompt(message: string, history: Array<{ role: string; content: string }>, loanContext: Record<string, unknown> | null) {
  // Construye el contexto que enviamos a Gemini: system prompt + historial + mensaje actual.
  const historyText = history
    .map((entry) => `${entry.role === "user" ? "Usuario" : "Asistente"}: ${entry.content}`)
    .join("\n");

  const loanContextText = loanContext ? `\nContexto anónimo del préstamo:\n${JSON.stringify(loanContext, null, 2)}` : "";

  return `Tu tarea es responder como Consejero Financiero de PrestaFast.\n\n${SYSTEM_PROMPT}\n\nHistorial reciente de la conversación:\n${historyText || "No hay historial previo."}\n\nMensaje actual del usuario:\n${message}${loanContextText}\n\nResponde en español de forma directa. Si el usuario pide ayuda con pagos, cuotas o reducción de deuda, da pasos concretos y ejemplos claros. Si no tienes suficiente información, pide los datos necesarios de forma amable.`;
}

function getTextFromChunk(chunk: any) {
  const candidate = chunk?.candidates?.[0];
  const parts = candidate?.content?.parts ?? [];
  return parts.map((part: any) => part?.text ?? "").join("");
}

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const message = String(body?.message ?? "").trim();
    const userId = String(body?.userId ?? "").trim();
    const loanContext = sanitizeLoanContext(body?.loanContext);

    // Ahora aplicamos rate-limit usando userId cuando esté disponible.
    if (isRateLimited(request, userId || undefined)) {
      return new Response(JSON.stringify({ error: "Has excedido el límite de peticiones. Intenta en un minuto." }), {
        status: 429,
        headers: { "content-type": "application/json" },
      });
    }

    if (!message || !userId) {
      return new Response(JSON.stringify({ error: "Mensaje y userId son requeridos." }), {
        status: 400,
        headers: { "content-type": "application/json" },
      });
    }

    await saveMessageToSupabase(userId, "user", message);

    const history = await getRecentHistory(userId);
    const prompt = buildPrompt(message, history, loanContext);

    // La clave de Gemini debe estar sólo en el servidor.
    const apiKey = env.GEMINI_API_KEY;
    if (!apiKey) {
      return new Response(JSON.stringify({ error: "La GEMINI_API_KEY no está configurada." }), {
        status: 500,
        headers: { "content-type": "application/json" },
      });
    }

    const ai = new GoogleGenAI({ apiKey });

    const encoder = new TextEncoder();
    const stream = new ReadableStream({
      async start(controller) {
        let fullText = "";
        let attempt = 0;

        const run = async () => {
          try {
            // Llama al stream de Gemini para recibir el texto en tiempo real.
            const response = await ai.models.generateContentStream({
              model: GEMINI_MODEL,
              contents: [{ role: "user", parts: [{ text: prompt }] }],
              config: {
                systemInstruction: SYSTEM_PROMPT,
                temperature: 0.7,
                maxOutputTokens: 700,
              },
            });

            for await (const chunk of response as AsyncIterable<any>) {
              const delta = getTextFromChunk(chunk);
              if (!delta) continue;
              fullText += delta;
              controller.enqueue(
                encoder.encode(`data: ${JSON.stringify({ type: "delta", content: delta })}\n\n`)
              );
            }

            await saveMessageToSupabase(userId, "assistant", fullText);
            controller.enqueue(encoder.encode(`data: ${JSON.stringify({ type: "done" })}\n\n`));
            controller.close();
          } catch (error: any) {
            // Si se detecta límite de cuota o throttling, reintentar con backoff exponencial.
            const messageText = String(error?.message ?? error ?? "");
            const isRateLimit = /429|quota|rate limit/i.test(messageText);

            if (isRateLimit && attempt < 2) {
              attempt += 1;
              const delay = 1000 * 2 ** attempt;
              await new Promise((resolve) => setTimeout(resolve, delay));
              return run();
            }

            controller.enqueue(
              encoder.encode(
                `data: ${JSON.stringify({ type: "error", content: "El asistente está muy solicitado ahora mismo, intenta en un momento." })}\n\n`
              )
            );
            controller.close();
          }
        };

        await run();
      },
    });

    return new Response(stream, {
      headers: {
        "content-type": "text/event-stream; charset=utf-8",
        "cache-control": "no-cache, no-transform",
        connection: "keep-alive",
      },
    });
  } catch (error) {
    return new Response(JSON.stringify({ error: "No se pudo procesar la solicitud del chatbot." }), {
      status: 500,
      headers: { "content-type": "application/json" },
    });
  }
}
