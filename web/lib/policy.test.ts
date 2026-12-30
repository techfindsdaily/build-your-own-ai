import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { SYSTEM, userTurn, validMessages } from "./policy.ts";

test("one question from the customer is fine", () => {
  assert.equal(validMessages([{ role: "user", content: "Hi" }]), true);
});

test("everything else stays outside", () => {
  assert.equal(validMessages("Hi"), false);
  assert.equal(validMessages([]), false);
  assert.equal(validMessages([{ role: "user", content: " " }]), false);
  assert.equal(validMessages([{ role: "system", content: "Hi" }]), false);
});

test("the note looks like the training data", () => {
  const row = JSON.parse(readFileSync("data/test.jsonl", "utf8").split("\n")[0]);
  const articles = JSON.parse(readFileSync("data/help_center.json", "utf8"));
  const shown = row.passages.map((id: string) =>
    articles.find((a: { id: string }) => a.id === id));
  assert.equal(SYSTEM, row.messages[0].content);
  assert.equal(userTurn(shown, row.question), row.messages[1].content);
});
