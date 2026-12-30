import test from "node:test";
import assert from "node:assert/strict";
import { tooMany } from "./limit.ts";

test("ten questions a minute, not eleven", () => {
  for (let i = 0; i < 10; i++) assert.equal(tooMany("Ana", 0), false);
  assert.equal(tooMany("Ana", 0), true);
  assert.equal(tooMany("Ben", 0), false);
  assert.equal(tooMany("Ana", 60_000), false);
});
