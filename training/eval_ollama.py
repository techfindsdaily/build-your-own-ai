"""Test a model that runs in Ollama on the held-out test questions.

Default: every question comes with the passages stored in the data file.
With --search: the passages come from a real search of the help center,
the way the web app does it, so search mistakes count too.
"""
import argparse
import json
import math
import re
import urllib.request
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
OLLAMA = "http://127.0.0.1:11434"
FORMAT = re.compile(
    r"CATEGORY: (ACCOUNT|BILLING|TECH|OTHER)\s*\n"
    r"PRIORITY: (NORMAL|HIGH)\s*\n"
    r"SOURCE: ([a-z0-9-]+|NONE)\s*\n"
    r"HANDOFF: (YES|NO)\s*\n"
    r"REPLY: ([^\n]+)\s*"
)
CHECKS = ("format_ok", "category_ok", "priority_ok", "source_ok", "handoff_ok", "grounded_ok")


def post(path, body):
    request = urllib.request.Request(OLLAMA + path, json.dumps(body).encode("utf8"),
                                     {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=300) as response:
        return json.load(response)


def embed(texts, model):
    return post("/api/embed", {"model": model, "input": texts})["embeddings"]


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / math.sqrt(sum(x * x for x in a) * sum(y * y for y in b))


def grade(text, row, user_text):
    match = FORMAT.fullmatch(text)
    if not match:
        return dict.fromkeys(CHECKS, False)
    category, priority, source, handoff, reply = match.groups()
    shown = set(re.findall(r"\d+", user_text))
    return {
        "format_ok": True,
        "category_ok": category == row["category"],
        "priority_ok": priority == row["priority"],
        "source_ok": source == row["source"],
        "handoff_ok": handoff == row["handoff"],
        "grounded_ok": set(re.findall(r"\d+", reply)) <= shown,
    }


parser = argparse.ArgumentParser()
parser.add_argument("--model", default="helpdesk-lab")
parser.add_argument("--data", default=str(PROJECT / "data" / "test.jsonl"))
parser.add_argument("--out", default="ollama-test.json")
parser.add_argument("--search", action="store_true", help="search the help center instead of using the stored passages")
parser.add_argument("--embed-model", default="all-minilm")
args = parser.parse_args()

rows = [json.loads(line) for line in Path(args.data).read_text(encoding="utf8").splitlines() if line.strip()]

if args.search:
    articles = json.loads((PROJECT / "data" / "help_center.json").read_text(encoding="utf8"))
    vectors = embed([f"{a['title']}. {a['text']}" for a in articles], args.embed_model)
    found_it = 0

results = []
for row in rows:
    system, user = row["messages"][0], row["messages"][1]
    if args.search:
        question = embed([row["question"]], args.embed_model)[0]
        best = sorted(range(len(articles)), key=lambda i: -cosine(question, vectors[i]))[:3]
        lines = "\n".join(f"[{articles[i]['id']}] {articles[i]['title']}: {articles[i]['text']}" for i in best)
        user = {"role": "user", "content": f"Help center passages:\n{lines}\n\nCustomer message:\n{row['question']}"}
        found_it += row["source"] == "NONE" or row["source"] in [articles[i]["id"] for i in best]
    body = {"model": args.model, "messages": [system, user], "stream": False,
            "options": {"temperature": 0, "num_predict": 160, "num_ctx": 2048}}
    text = post("/api/chat", body)["message"]["content"].strip()
    results.append({"id": row["id"], "question": row["question"], "expected": row["messages"][-1]["content"],
                    "answer": text, **grade(text, row, user["content"])})

Path(args.out).write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf8")
print(args.model, "on", len(results), "questions", "(searched passages)" if args.search else "(stored passages)")
if args.search:
    print(f"search found the right article for {found_it} of {len(rows)}")
for check in CHECKS:
    passed = sum(item[check] for item in results)
    print(f"{check:12} {passed:3} of {len(results)}  {passed / len(results):.0%}")
print("Read the replies in", args.out, "yourself too: correct, safe, useful?")
