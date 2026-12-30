import { appendFile } from "node:fs/promises";

type Entry = { status: string; ms: number; tokens?: number };

export function log(entry: Entry) {
  const time = new Date().toISOString();
  const line = JSON.stringify({ time, ...entry }) + "\n";
  return appendFile("visits.ndjson", line).catch(() => {});
}
