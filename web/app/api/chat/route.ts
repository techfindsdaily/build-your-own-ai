import { parseAnswer } from "@/lib/answer";
import { tooMany } from "@/lib/limit";
import { log } from "@/lib/log";
import { SYSTEM, userTurn, validMessages } from "@/lib/policy";
import { readLines } from "@/lib/ndjson";
import { retrieve } from "@/lib/retrieve";

const OLLAMA = process.env.OLLAMA_URL ?? "http://127.0.0.1:11434";
const MODEL = process.env.OLLAMA_MODEL ?? "helpdesk-lab";

export async function POST(request: Request) {
  const start = Date.now();
  const visitor = request.headers.get("x-forwarded-for") ?? "unknown";
  if (tooMany(visitor)) {
    log({ status: "too many", ms: 0 });
    return new Response("Please wait a minute\n", { status: 429 });
  }
  if (Number(request.headers.get("content-length")) > 20_000) {
    return new Response("That's too long\n", { status: 413 });
  }
  const body = await request.json().catch(() => null);
  if (!validMessages(body?.messages)) {
    return new Response("Invalid conversation\n", { status: 400 });
  }
  const question = body.messages.at(-1).content;
  const sources = await retrieve(question).catch(() => null);
  if (!sources) return new Response("Ollama isn't running\n", { status: 502 });
  const messages = [
    { role: "system", content: SYSTEM },
    ...body.messages.slice(0, -1),
    { role: "user", content: userTurn(sources, question) },
  ];
  const signal = AbortSignal.any([request.signal, AbortSignal.timeout(60_000)]);
  const response = await fetch(`${OLLAMA}/api/chat`, {
    signal,
    method: "POST",
    body: JSON.stringify({
      model: MODEL,
      messages,
      stream: true,
      options: { temperature: 0, num_ctx: 2048, num_predict: 160 },
    }),
  }).catch(() => null);
  if (!response?.ok) {
    return new Response(`No model called ${MODEL}\n`, { status: 502 });
  }
  const encoder = new TextEncoder();
  const belt = new ReadableStream({
    async start(out) {
      const send = (event: object) =>
        out.enqueue(encoder.encode(JSON.stringify(event) + "\n"));
      send({ sources });
      let raw = "";
      try {
        for await (const part of readLines(response.body!)) {
          if (part.message?.content) send({ delta: part.message.content });
          raw += part.message?.content ?? "";
          if (!part.done) continue;
          send({ done: true });
          const status = parseAnswer(raw).complete ? "answered" : "broken";
          log({ status, ms: Date.now() - start, tokens: part.eval_count });
        }
      } catch {
        if (!request.signal.aborted) send({ error: "The answer was cut off" });
      }
      if (!request.signal.aborted) out.close();
    },
  });
  return new Response(belt);
}
