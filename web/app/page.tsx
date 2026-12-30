"use client";
import { useRef, useState } from "react";
import type { FormEvent } from "react";
import Conversation from "@/components/Conversation";
import Inbox from "@/components/Inbox";
import Slip from "@/components/Slip";
import type { Ticket, Turn } from "@/lib/desk";
import { readLines } from "@/lib/ndjson";

export default function Page() {
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [openId, setOpenId] = useState(0);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const stop = useRef<AbortController>(null);
  const ticket = tickets.find((item) => item.id === openId);

  async function send(event: FormEvent) {
    event.preventDefault();
    if (input.length > 1500) {
      setError("Please write 1,500 characters at most");
      return;
    }
    const id = Date.now();
    const turn: Turn = { question: input, raw: "", sources: [], done: false };
    const save = () =>
      setTickets((old) => [
        { id, turns: [{ ...turn }] },
        ...old.filter((item) => item.id !== id),
      ]);
    save();
    setOpenId(id);
    setInput("");

    setBusy(true);
    setError("");
    stop.current = new AbortController();
    try {
      const response = await fetch("/api/chat", {
        signal: stop.current.signal,
        method: "POST",
        body: JSON.stringify({ messages: [{ role: "user", content: input }] }),
      });
      if (!response.ok) throw new Error(await response.text());
      for await (const part of readLines(response.body!)) {
        if (part.error) throw new Error(part.error);
        if (part.sources) turn.sources = part.sources;
        if (part.delta) turn.raw += part.delta;
        if (part.done) turn.done = true;
        save();
      }
      if (!turn.done) throw new Error("The answer was cut off");
    } catch (problem) {
      setTickets((old) => old.filter((item) => item.id !== id));
      setInput(turn.question);
      const stopped = stop.current.signal.aborted;
      setError(stopped ? "Stopped" : (problem as Error).message);
    }
    setBusy(false);
  }

  return (
    <main className="flex h-full">
      <Inbox tickets={tickets} openId={openId} onOpen={setOpenId} />
      <Conversation
        ticket={ticket}
        input={input}
        onInput={setInput}
        onSend={send}
        busy={busy}
        error={error}
        onStop={() => stop.current?.abort()}
      />
      {ticket && <Slip turn={ticket.turns[0]} />}
    </main>
  );
}
