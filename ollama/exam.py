import json
import urllib.request

from grader import grade

URL = "http://localhost:11434/api/chat"


def ask(messages):
    order = {"model": "helpdesk-lab", "messages": messages, "stream": False}
    request = urllib.request.Request(URL, json.dumps(order).encode())
    with urllib.request.urlopen(request) as reply:
        return json.load(reply)["message"]["content"].strip()


points = [0] * 6
rows = open("test.jsonl", encoding="utf-8").read().splitlines()
for line in rows:
    row = json.loads(line)
    system, user, _ = row["messages"]
    truth = [row[k] for k in ("category", "priority", "source", "handoff")]
    result = grade(ask([system, user]), truth, user["content"])
    points = [p + r for p, r in zip(points, result)]
    print(".", end="", flush=True)

print()
names = ["form", "category", "priority", "source", "handoff", "numbers"]
for name, p in zip(names, points):
    print(f"{name:9} {p} of {len(rows)}")
