export const SYSTEM =
  "You are the support assistant for Fernbase, " +
  "a fictional team workspace app. " +
  "Answer the customer using only the help center passages in the message. " +
  "Return exactly five lines: CATEGORY: ACCOUNT|BILLING|TECH|OTHER, " +
  "PRIORITY: NORMAL|HIGH, SOURCE: the id of the passage you used or NONE, " +
  "HANDOFF: YES|NO, REPLY: one or two short sentences. " +
  "If the passages do not answer the question, " +
  "use SOURCE: NONE and HANDOFF: YES " +
  "and say that a support agent will follow up. " +
  "Never ask for passwords, codes or card numbers, " +
  "never promise an outcome, and never invent facts.";

type Passage = { id: string; title: string; text: string };

export function userTurn(passages: Passage[], question: string) {
  const lines = passages.map((p) => `[${p.id}] ${p.title}: ${p.text}`);
  return `Help center passages:
${lines.join("\n")}

Customer message:
${question}`;
}

export type Message = { role: "user" | "assistant"; content: string };

export function validMessages(input: unknown): input is Message[] {
  if (!Array.isArray(input)) return false;
  if (input.length > 11 || input.length % 2 === 0) return false;
  return input.every((message, i) => {
    const turn = i % 2 === 0 ? "user" : "assistant";
    const text = message?.content;
    if (message?.role !== turn || typeof text !== "string") return false;
    return text.trim() !== "" && text.length <= 1500;
  });
}
