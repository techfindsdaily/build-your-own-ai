import Link from "next/link";
import { BookOpenText, Cpu, Inbox, Leaf } from "lucide-react";

export default function Sidebar() {
  return (
    <aside className="flex w-56 flex-col bg-card px-4 py-5">
      <div className="flex items-center gap-3">
        <span className="rounded-xl bg-fern p-2 text-white">
          <Leaf size={20} aria-hidden />
        </span>
        <p className="font-display text-lg font-semibold">Fernbase</p>
      </div>
      <nav className="mt-8 flex flex-col gap-1 font-medium">
        <Link href="/" className="flex gap-3 rounded-xl bg-moss p-3">
          <Inbox size={20} aria-hidden />
          Inbox
        </Link>
        <Link href="/help" className="flex gap-3 rounded-xl p-3">
          <BookOpenText size={20} aria-hidden />
          Help center
        </Link>
      </nav>
      <div className="mt-auto rounded-xl bg-paper p-3 text-sm">
        <p className="flex items-center gap-2 font-semibold">
          <Cpu size={16} aria-hidden />
          Local model
        </p>
        <p className="text-soft">helpdesk-lab</p>
      </div>
    </aside>
  );
}
