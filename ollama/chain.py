import json
import urllib.request

from grader import grade

URL = "http://localhost:3000/api/chat"


def ask(question):
    body = {"messages": [{"role": "user", "content": question}]}
    request = urllib.request.Request(URL, json.dumps(body).encode())
    with urllib.request.urlopen(request) as reply:
        events = [json.loads(line) for line in reply]
    answer = "".join(event.get("delta", "") for event in events)
    return json.dumps(events[0]["sources"]), answer


points = [0] * 6
rows = open("test.jsonl", encoding="utf-8").read().splitlines()
for line in rows:
    row = json.loads(line)
    truth = [row[k] for k in ("category", "priority", "source", "handoff")]
    articles, answer = ask(row["question"])
    result = grade(answer, truth, articles)
    points = [p + r for p, r in zip(points, result)]
    if not result[3]:
        print(row["id"], "|", row["question"], "|", row["source"])

print()
names = ["form", "category", "priority", "source", "handoff", "numbers"]
for name, p in zip(names, points):
    print(f"{name:9} {p} of {len(rows)}")
