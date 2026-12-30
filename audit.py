import json

seen = {}
for name in ["train", "validation", "test"]:
    lines = open(f"data/{name}.jsonl", encoding="utf-8").read().splitlines()
    rows = [json.loads(line) for line in lines]
    seen[name] = {row["source"] for row in rows} - {"NONE"}
    print(name, len(rows), "questions,", len(seen[name]), "articles")

print("in both:", seen["train"] & seen["test"])
