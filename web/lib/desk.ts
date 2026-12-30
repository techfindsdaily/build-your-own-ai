import type { Source } from "./retrieve";

export type Turn = {
  question: string;
  raw: string;
  sources: Source[];
  done: boolean;
};

export type Ticket = { id: number; turns: Turn[] };
