"use client";
import { useState } from "react";
import type { FormEvent } from "react";
import type { Source } from "@/lib/retrieve";

export default function Help() {
  const [question, setQuestion] = useState("");
  const [found, setFound] = useState<Source[]>([]);

  async function search(event: FormEvent) {
    event.preventDefault();
    const q = encodeURIComponent(question);
    const response = await fetch(`/api/search?q=${q}`);
    if (response.ok) setFound(await response.json());
  }

  return (
    <main className="max-w-3xl p-8">
      <h1 className="font-display text-3xl font-semibold">Help center</h1>
      <form onSubmit={search} className="mt-6 flex gap-3">
        <input
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          placeholder="Ask in your own words"
          className="flex-1 rounded-xl border border-line bg-card p-3"
        />
        <button className="rounded-xl bg-fern px-5 text-white">Search</button>
      </form>
      {found.map((source) => (
        <article key={source.id} className="mt-4 rounded-xl bg-card p-4">
          <h2 className="font-semibold">{source.title}</h2>
          <p className="text-fern">{Math.round(source.score * 100)}%</p>
          <p className="text-soft">{source.text}</p>
        </article>
      ))}
    </main>
  );
}
