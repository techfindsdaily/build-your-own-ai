import re

FORMAT = re.compile(
    r"CATEGORY: (ACCOUNT|BILLING|TECH|OTHER)\n"
    r"PRIORITY: (NORMAL|HIGH)\n"
    r"SOURCE: ([a-z0-9-]+|NONE)\n"
    r"HANDOFF: (YES|NO)\n"
    r"REPLY: ([^\n]+)")


def grade(text, truth, articles):
    match = FORMAT.fullmatch(text)
    if not match:
        return [False] * 6
    category, priority, source, handoff, reply = match.groups()
    known = set(re.findall(r"\d+", articles))
    numbers = set(re.findall(r"\d+", reply))
    labels = [a == b for a, b in zip([category, priority, source, handoff], truth)]
    return [True] + labels + [numbers <= known]
