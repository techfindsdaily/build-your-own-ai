import { readFileSync } from "node:fs";

const lines = readFileSync("visits.ndjson", "utf8").trim().split("\n");
const visits = lines.map((line) => JSON.parse(line));

const count = {};
for (const { status } of visits) count[status] = (count[status] ?? 0) + 1;
console.log(count);

const times = visits.filter((v) => v.tokens).map((v) => v.ms);
times.sort((a, b) => a - b);
console.log("middle:", times[Math.floor(times.length / 2)], "ms");
console.log("slowest:", times.at(-1), "ms");
