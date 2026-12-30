const visits = new Map<string, number[]>();

export function tooMany(visitor: string, now = Date.now()) {
  const old = visits.get(visitor) ?? [];
  const recent = old.filter((time) => now - time < 60_000);
  recent.push(now);
  visits.set(visitor, recent);
  return recent.length > 10;
}
