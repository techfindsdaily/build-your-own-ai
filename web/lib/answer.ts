const FORMAT = new RegExp(
  "^CATEGORY: (ACCOUNT|BILLING|TECH|OTHER)\n" +
    "PRIORITY: (NORMAL|HIGH)\n" +
    "SOURCE: ([a-z0-9-]+|NONE)\n" +
    "HANDOFF: (YES|NO)\n" +
    "REPLY: ([^\n]+)$",
);

export function parseAnswer(raw: string) {
  const found: Record<string, string> = {};
  for (const line of raw.split("\n")) {
    const [name, ...rest] = line.split(": ");
    found[name] = rest.join(": ");
  }
  return {
    category: found.CATEGORY ?? "",
    priority: found.PRIORITY ?? "",
    source: found.SOURCE ?? "",
    handoff: found.HANDOFF ?? "",
    reply: found.REPLY ?? "",
    complete: FORMAT.test(raw.trim()),
  };
}
