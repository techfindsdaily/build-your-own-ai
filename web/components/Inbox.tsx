import type { Ticket } from "@/lib/desk";

type Props = {
  tickets: Ticket[];
  openId: number;
  onOpen: (id: number) => void;
};

export default function Inbox({ tickets, openId, onOpen }: Props) {
  return (
    <section className="w-72 border-r border-line p-4">
      <h1 className="font-display text-2xl font-semibold">Inbox</h1>
      {tickets.map((ticket) => (
        <button
          key={ticket.id}
          onClick={() => onOpen(ticket.id)}
          className={`mt-3 w-full rounded-xl p-3 text-left ${
            ticket.id === openId ? "bg-moss" : "bg-card"
          }`}
        >
          {ticket.turns[0].question}
        </button>
      ))}
    </section>
  );
}
