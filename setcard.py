"""Set one Western European placard in a monospaced face."""
import argparse
import sys
import re
import unicodedata


def setcard(message, width):
    if width <= 0:
        raise ValueError("width must be positive")
    # A nonbreaking space is one printed cell, not a candidate cut.
    message = unicodedata.normalize("NFC", message)
    words = [w.replace("\u00a0", " ") for w in re.split(r"[ \t\n\r\v\f]+", message) if w]
    for w in words:
        try:
            w.encode("cp1252")
        except UnicodeEncodeError as exc:
            raise ValueError(f"unsupported character U+{ord(w[exc.start]):04X}: "
                             "use printable Windows-1252") from None
        if not w.isprintable():
            raise ValueError("use printable words, not control or invisible characters")
    if any(len(w) > width for w in words):
        raise ValueError("one word is wider than the card")
    n = len(words)
    scores = [None] * n + [(0, 0)]
    after = [None] * n
    for i in reversed(range(n)):
        used = -1
        for j in range(i + 1, n + 1):
            used += 1 + len(words[j - 1])
            if used > width:
                break
            lines, waste = scores[j]
            cost = (1 + lines, waste + (width - used) ** 2)
            if scores[i] is None or cost <= scores[i]:
                scores[i], after[i] = cost, j
    rows = []
    i = 0
    while i < n:
        j = after[i]
        rows.append(" ".join(words[i:j]))
        i = j
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("width", type=int)
    args = p.parse_args()
    try:
        for line in setcard(sys.stdin.read(), args.width):
            print(line.center(args.width).rstrip())
    except ValueError as exc:
        p.error(str(exc))
