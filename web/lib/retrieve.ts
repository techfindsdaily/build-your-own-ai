import articles from "@/data/help_center.json";

export type Source = {
  id: string;
  title: string;
  text: string;
  score: number;
};

const OLLAMA = process.env.OLLAMA_URL ?? "http://127.0.0.1:11434";

async function embed(input: string[]): Promise<number[][]> {
  const response = await fetch(`${OLLAMA}/api/embed`, {
    method: "POST",
    body: JSON.stringify({ model: "all-minilm", input }),
  });
  if (!response.ok) throw new Error("No embedding model");
  return (await response.json()).embeddings;
}

function closeness(a: number[], b: number[]) {
  return a.reduce((sum, x, i) => sum + x * b[i], 0);
}

let shelf: number[][] = [];

export async function retrieve(question: string): Promise<Source[]> {
  if (!shelf.length) {
    shelf = await embed(articles.map((a) => `${a.title}. ${a.text}`));
  }
  const [place] = await embed([question]);
  return articles
    .map((article, i) => ({ ...article, score: closeness(place, shelf[i]) }))
    .sort((a, b) => b.score - a.score)
    .slice(0, 3);
}
