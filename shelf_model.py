"""Classify short shelf notes using similarity to labeled fictional examples."""
import re

EXAMPLES = {
    "empty": ("empty", "shelf is empty", "nothing on shelf", "no units on shelf",
              "shelf looks bare", "sold out"),
    "stock visible": ("stock visible", "units still on shelf", "shelf has stock",
                      "products are visible", "some units left"),
}


def tokens(text):
    return set(re.findall(r"[a-z]+", text.casefold()))


def classify(note):
    words = tokens(note)
    if not words:
        return None
    examples = [(label, tokens(example)) for label, phrases in EXAMPLES.items()
                for example in phrases]
    for label, example in examples:
        if words == example:
            return label
    if words & {"not", "no", "never", "unsure", "maybe", "unclear", "nothing"}:
        return None

    scores = {label: 0.0 for label in EXAMPLES}
    for label, example in examples:
        score = len(words & example) / len(words | example)
        scores[label] = max(scores[label], score)
    best, runner_up = sorted(scores, key=scores.get, reverse=True)
    if scores[best] >= 0.6 and scores[best] - scores[runner_up] >= 0.2:
        return best
    return None
