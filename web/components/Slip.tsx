import { CircleCheck, Hand } from "lucide-react";
import { parseAnswer } from "@/lib/answer";
import type { Turn } from "@/lib/desk";

function Field({ name, value }: { name: string; value: string }) {
  return (
    <div className="rounded-xl bg-paper p-3">
      <p className="text-xs text-soft">{name}</p>
      <p className="font-semibold">{value || "…"}</p>
    </div>
  );
}

export default function Slip({ turn }: { turn: Turn }) {
  const answer = parseAnswer(turn.raw);
  const person = !answer.complete || answer.handoff === "YES";
  return (
    <aside className="w-72 space-y-3 border-l border-line bg-card p-5">
      <h2 className="font-display text-xl font-semibold">Routing slip</h2>
      <Field name="Category" value={answer.category} />
      <Field name="Priority" value={answer.priority} />
      <Field name="Article" value={answer.source} />
      <h3 className="pt-2 text-xs text-soft">Found in the help center</h3>
      {turn.sources.map((source) => (
        <p
          key={source.id}
          className={source.id === answer.source ? "font-bold text-fern" : ""}
        >
          {source.title}
        </p>
      ))}
      {turn.done && (
        <p
          className={`flex gap-2 rounded-xl p-3 font-semibold ${
            person ? "bg-honey text-marigold" : "bg-moss text-fern"
          }`}
        >
          {person ? <Hand size={20} /> : <CircleCheck size={20} />}
          {person ? "Needs a person" : "Answered"}
        </p>
      )}
    </aside>
  );
}
