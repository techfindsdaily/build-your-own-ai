import test from "node:test";
import assert from "node:assert/strict";
import { readLines } from "./ndjson.ts";

test("one byte at a time", async () => {
  const text = '{"delta":"café"}\n{"done":true}\n';
  const belt = new ReadableStream<Uint8Array>({
    start(out) {
      const bytes = new TextEncoder().encode(text);
      for (const byte of bytes) out.enqueue(Uint8Array.of(byte));
      out.close();
    },
  });
  const events = [];
  for await (const event of readLines(belt)) events.push(event);
  assert.deepEqual(events, [{ delta: "café" }, { done: true }]);
});
