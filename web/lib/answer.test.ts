import test from "node:test";
import assert from "node:assert/strict";
import { parseAnswer } from "./answer.ts";

const GOOD = `CATEGORY: ACCOUNT
PRIORITY: HIGH
SOURCE: account-takeover
HANDOFF: YES
REPLY: Change your password now.`;

test("a good answer is complete", () => {
  const answer = parseAnswer(GOOD);
  assert.equal(answer.priority, "HIGH");
  assert.equal(answer.complete, true);
});

test("a friendly sentence is not", () => {
  const answer = parseAnswer("Yes, you can pay with PayPal.");
  assert.equal(answer.complete, false);
});
