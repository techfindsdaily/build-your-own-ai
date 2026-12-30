import json
import re

articles = json.load(open("help_center.json", encoding="utf-8"))
questions = json.load(open("questions.json", encoding="utf-8"))
problems = 0

for article in articles:
    name = article["id"]
    if name not in questions:
        print(name, "has no questions yet")
        problems += 1
        continue
    known = re.findall(r"\d+", article["text"])
    for number in re.findall(r"\d+", questions[name]["reply"]):
        if number not in known:
            print(name, "says", number, "but the article doesn't")
            problems += 1

print(len(articles), "articles,", problems, "problems")
