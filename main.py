"""Worst sentence in a code review - fresh build.

Writes one standalone review line (<=280 chars incl. newline) to
entry.txt in MAKEFUN_OUTPUT_DIR (fallback ./entry.txt) and stdout.
Candidates are scored against the published brief, in order:
single review sentence, recognition laugh, concrete specificity,
one-breath desk voice, and a fresh angle over stock complaints.
"""

import os

MAX_CHARS = 280

# Each candidate is meant to be heard across a desk, no setup.
LINES = [
    "Your test passes because it asserts the bug by name.",
    "Rename final_final2, then we can talk about the rest of this pull request.",
    "The comment says temporary, but the blame says 2019.",
    "This would work if merged, and that is why I will not approve it.",
    "I understood the removed line at once, which is more than I can say for this diff.",
    "I read the whole pull request and the deleted lines are the only ones I would keep.",
    "I've read this diff twice, and the only line that made sense is the one in red.",
    "All the tests are green and I still would not ship this on a Friday.",
]

# Concrete anchors a reviewer actually stares at, including the
# diff view itself: deleted lines render red.
ANCHORS = ["diff", "pull request", "test", "tests", "final_final2",
           "blame", "merged", "ship", "removed line", "in red",
           "deleted lines"]
# The sting: effort spent, comprehension or trust withheld.
STING = ["more than i can say", "still would not", "will not approve",
         "asserts the bug", "says 2019", "only line", "made sense",
         "twice", "only ones i would keep"]
STALE = ["works on my machine", "does not compile", "feel bad",
         "your code is bad"]


def evaluate(line):
    low = line.lower()
    score = 0
    # 1. One sentence, said as itself.
    if line.endswith(".") and line.count(".") == 1:
        score += 30
    if "\n" in line or not line.strip():
        score -= 100
    # 2. Recognition laugh: a contrast or reversal.
    if any(w in low for w in ("because", "but", "and that is why",
                              "which is more")):
        score += 12
    # 3. Specificity.
    score += 9 * sum(1 for a in ANCHORS if a in low)
    # 4. One breath: comfortable spoken length.
    score += max(0, 14 - abs(len(line) - 95) // 6)
    # 5. Freshness + sting, minus stock complaints.
    score += 11 * sum(1 for s in STING if s in low)
    score -= 25 * sum(1 for s in STALE if s in low)
    if len(line) + 1 > MAX_CHARS:
        score -= 200
    return score


def pick():
    ranked = sorted(LINES, key=lambda s: (evaluate(s), -len(s)),
                    reverse=True)
    return ranked[0]


def main():
    winner = pick()
    payload = winner + "\n"
    assert 1 <= len(payload) <= MAX_CHARS, len(payload)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.txt")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(payload)
    except OSError:
        with open("entry.txt", "w", encoding="utf-8") as fh:
            fh.write(payload)
    print(winner)


if __name__ == "__main__":
    main()
