"""Chapter 1: the same job done twice. Which category does a customer's question belong to?

First with rules a person wrote, then with numbers counted from examples. Python's own library only:
    python3 demos/rules_vs_learning.py          (from the project folder)

This is a teaching example, not the book's model. It uses the questions and categories of data/*.jsonl.
"""
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
CATEGORIES = ["ACCOUNT", "BILLING", "TECH", "OTHER"]


def load(split):
    """Every question once, with its category. (The dataset repeats some, with other passages.)"""
    rows = [json.loads(line) for line in (DATA / f"{split}.jsonl").read_text(encoding="utf-8").splitlines()]
    return list({row["question"]: row["category"] for row in rows}.items())


def rules(question, back=False):
    """The rules, written by hand. `back`: one more rule, to catch 'can I get my payment back?'"""
    text = question.lower()
    if back and "back" in text:
        return "BILLING"
    if "password" in text:
        return "ACCOUNT"
    elif "refund" in text or "invoice" in text:
        return "BILLING"
    elif "crash" in text:
        return "TECH"
    else:
        return "OTHER"


def words(text):
    return re.findall(r"[a-z']+", text.lower())


def train(examples):
    """Learning, in its smallest form: count how often each word appears in each category."""
    counts = {category: Counter() for category in CATEGORIES}
    questions = Counter()
    for question, category in examples:
        counts[category].update(words(question))
        questions[category] += 1
    return counts, questions


def predict(model, question):
    """How likely is each category, given the words? Words never seen in training say nothing (naive Bayes)."""
    counts, questions = model
    vocabulary = {word for counter in counts.values() for word in counter}
    score = {}
    for category in CATEGORIES:
        total = sum(counts[category].values()) + len(vocabulary)
        score[category] = math.log(questions[category] / sum(questions.values()))
        score[category] += sum(math.log((counts[category][word] + 1) / total) for word in words(question) if word in vocabulary)
    top = max(score.values())
    weight = {category: math.exp(value - top) for category, value in score.items()}
    return {category: value / sum(weight.values()) for category, value in weight.items()}


def main():
    examples, unseen = load("train"), load("test")
    model = train(examples)
    learned = lambda question: max(CATEGORIES, key=predict(model, question).get)
    right = lambda sort, rows: sum(sort(question) == category for question, category in rows)
    if "--json" in sys.argv:
        ask = ["Can I get a refund?", "Can I get this month's payment back?", "I want my money back for the yearly plan", "I applied for the non-profit discount, when will I hear back?"]
        print(json.dumps({
            "examples": len(examples), "per": dict(model[1]), "unseen": len(unseen), "rules": right(rules, unseen), "learned": right(learned, unseen),
            "rulesByCategory": {c: [sum(rules(q) == c for q, k in unseen if k == c), sum(k == c for _, k in unseen)] for c in CATEGORIES},
            "learnedByCategory": {c: [sum(learned(q) == c for q, k in unseen if k == c), sum(k == c for _, k in unseen)] for c in CATEGORIES},
            "ask": {q: {"rules": rules(q), "with back": rules(q, True), "learned": learned(q), "likely": {c: round(p, 3) for c, p in predict(model, q).items()}, "counts": {w: [model[0][c][w] for c in CATEGORIES] for w in words(q)}} for q in ask},
            "rows": [[q, c, rules(q), learned(q)] for q, c in unseen],
            "words": {w: [model[0][c][w] for c in CATEGORIES] for w in ["payment", "password", "app", "plan", "refund", "money", "account", "slow", "back", "yearly", "month", "invoice"]},
        }, indent=1))
        return
    print(f"learned from {len(examples)} questions, tested on {len(unseen)} it has never seen\n")
    print(f"{'question':<44}{'rules':<10}{'learned':<10}right answer")
    for question, category in unseen[:]:
        print(f"{question[:42]:<44}{rules(question):<10}{learned(question):<10}{category}")
    print(f"\nrules    {right(rules, unseen)} of {len(unseen)} right")
    print(f"learned  {right(learned, unseen)} of {len(unseen)} right")


if __name__ == "__main__":
    main()
