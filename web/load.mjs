const url = "http://localhost:3000/api/chat";
const messages = [{ role: "user", content: "How do refunds work?" }];

async function ask() {
  const start = Date.now();
  const body = JSON.stringify({ messages });
  const response = await fetch(url, { method: "POST", body });
  await response.text();
  return (Date.now() - start) / 1000;
}

await ask();
for (const people of [1, 5, 20]) {
  const times = await Promise.all(Array.from({ length: people }, ask));
  console.log(people, "at once:", Math.max(...times).toFixed(1), "seconds");
}
