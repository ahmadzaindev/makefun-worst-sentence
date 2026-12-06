"""The Worst Sentence in a Code Review.

One line, at most 280 characters: the single most painful
sentence someone could hear in a code review, said as the line
itself with no setup. The program weighs candidates the way the
brief does: one such sentence first, then a laugh of
recognition, then specificity (a diff, a variable, a test, a
release), then a real desk voice in one breath, then freshness
beyond the stock lines.
"""

import os
import re

LIMIT = 280

CANDIDATES = [
    "This code is bad and you should feel bad about writing it "
    "the way you wrote it.",
    "Your tests pass because they assert the bug.",
    "All 214 tests pass, and somehow that makes me trust this "
    "less.",
    "This works, but I would not merge it into a codebase I "
    "liked.",
    "Rename data2, then we will talk about the other forty "
    "things in this pull request.",
    "I have read this diff three times, and the only line I "
    "fully understand is the one you deleted.",
]

# The concrete thing the reviewer is looking at.
SPECIFIC = ("diff", "tests", "test", "variable", "data2",
            "pull request", "release", "deleted", "214", "merge")
# Depth of the wound: effort spent, comprehension withheld.
PAIN = ("three times", "only line", "somehow", "fully understand",
        "other forty")
# Stock lines earn nothing.
STOCK = ("works on my machine", "does not compile", "feel bad")


def score(text):
    low = text.lower()
    points = 0
    points += 5 * sum(bool(re.search(r"\b" + re.escape(w) + r"\b", low))
                      for w in SPECIFIC)
    points += 4 * sum(w in low for w in PAIN)
    if any(w in low for w in STOCK):
        points -= 12
    if text.count(".") == 1:
        points += 4                        # one breath, no setup
    if len(text) > LIMIT:
        points -= 100
    points -= abs(len(text) - 100) // 20
    return points


def main():
    best = max(CANDIDATES, key=score)
    assert 1 <= len(best) + 1 <= LIMIT, f"gate: {len(best)} chars"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as fh:
            fh.write(best + "\n")
    except OSError:
        with open("entry.txt", "w", encoding="utf-8") as fh:
            fh.write(best + "\n")
    print(best)


if __name__ == "__main__":
    main()
