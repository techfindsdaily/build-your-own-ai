import type { FormEvent } from "react";
import { Send, Square } from "lucide-react";
import { parseAnswer } from "@/lib/answer";
import type { Ticket } from "@/lib/desk";

type Props = {
  ticket?: Ticket;
  input: string;
  onInput: (text: string) => void;
  onSend: (event: FormEvent) => void;
  busy: boolean;
  error: string;
  onStop: () => void;
};

export default function Conversation(props: Props) {
  const { ticket, input, onInput, onSend, busy, error, onStop } = props;
  return (
    <section className="flex flex-1 flex-col p-6">
      <div className="flex-1 space-y-4">
        {ticket?.turns.map((turn, i) => (
          <div key={i} className="space-y-4">
            <p className="ml-auto w-fit rounded-2xl bg-ink p-4 text-white">
              {turn.question}
            </p>
            <p className="w-fit rounded-2xl bg-card p-4">
              {parseAnswer(turn.raw).reply ||
                (turn.done ? "A person will answer this." : "…")}
            </p>
          </div>
        ))}
      </div>
      {error && (
        <p role="alert" className="mb-3 rounded-xl bg-blush p-3 text-alarm">
          {error}
        </p>
      )}
      <form onSubmit={onSend} className="flex gap-3">
        <input
          aria-label="Customer message"
          value={input}
          onChange={(event) => onInput(event.target.value)}
          className="flex-1 rounded-xl border border-line bg-card p-3"
        />
        {busy ? (
          <button
            key="stop"
            type="button"
            onClick={onStop}
            className="flex gap-2 rounded-xl bg-alarm p-3 text-white"
          >
            <Square size={20} aria-hidden />
            Stop
          </button>
        ) : (
          <button className="flex gap-2 rounded-xl bg-fern p-3 text-white">
            <Send size={20} aria-hidden />
            Send
          </button>
        )}
      </form>
    </section>
  );
}
