"""Enumerate every legal partition; compare both optimum and tie-breaking."""
from itertools import product
from setcard import setcard


def oracle(words, width):
    candidates = []
    for cuts in product([False, True], repeat=len(words)-1):
        rows = [words[0]]
        for cut, w in zip(cuts, words[1:]):
            if cut:
                rows.append(w)
            else:
                rows[-1] += " " + w
        sizes = tuple(map(len, rows))
        if max(sizes) <= width:
            candidates.append(((len(rows), sum((width-s)**2 for s in sizes),
                                tuple(-s for s in sizes)), rows))
    return min(candidates)[1]


n = 0
for count in range(1, 7):
    for words in product(["a", "bb", "ccc"], repeat=count):
        for width in range(3, 10):
            assert setcard(" ".join(words), width) == oracle(words, width)
            n += 1
assert setcard("  \n ", 3) == []
assert setcard("a\t b", 3) == ["a b"]
for message, width in [("wide", 3), ("界", 3), ("", 0), ("a\x00", 3)]:
    try:
        setcard(message, width)
    except ValueError:
        pass
    else:
        raise AssertionError((message, width))
print(n, "layouts match exhaustive partition search; edge cases pass")
assert setcard("Please do not\u00a0enter until the bell rings", 16) == [
    "Please do", "not enter until", "the bell rings"]

from tentcard import sign
for message,width in [("",18),("ok",3),("ok",65),("word " * 9,4),("x"*19,18)]:
    try:
        sign(message,width)
    except ValueError:
        pass
    else:
        raise AssertionError((message,width))
assert setcard("Re\u0301serve\u0301 pour Zoe\u0308", 7) == ["Réservé", "pour", "Zoë"]
for bad in ["many\u200bwords", "a\u00adb", "unknown 漢"]:
    try:
        sign(bad)
    except ValueError:
        pass
    else:
        raise AssertionError(bad)
assert sign("ok", 4).startswith(b"%PDF-1.4")
print("invalid signs rejected; minimum-width sign accepted")
