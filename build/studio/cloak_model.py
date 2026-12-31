"""One authoritative model for studio-cloak-v1 (the cloakroom: ten coats handed back at random).

A shuffle hands coat i to hook PERM[j][i]; a coat is home when PERM[j][i] == i. A shuffle with no coat home is a
derangement. Every count on screen (shuffles done, tokens per column, the 368, the room sizes, the percentages) is read
from here. Verified in docs/studio/verification/studio-cloak-v1.md.

Seed choice (disclosed): seeds 1 to 12,000 were scanned; seed 2887 was chosen because its 1,000 shuffles give exactly
368 with no coat home (theory 367.9) and its first three shuffles show 1 match, 2 matches, then none. The claims rest
on the exact counts below, not on the sample.
"""
import math
import random
from fractions import Fraction

N = 10                       # coats in the cloakroom
TRIALS = 1000
SEED = 2887
COLS = ("0", "1", "2", "3", "4+")


def derangements(n):
    """D(n) by the recurrence D(n) = (n - 1)(D(n - 1) + D(n - 2)), D(0) = 1, D(1) = 0"""
    a, b = 1, 0
    if n == 0:
        return 1
    for k in range(2, n + 1):
        a, b = b, (k - 1) * (a + b)
    return b


def p_none(n):
    return Fraction(derangements(n), math.factorial(n))


def p_none_pct(n, digits=2):
    """exact chance that nobody gets their own coat, as a percent string; large n uses the alternating series, whose
    error after 30 terms is below 1/30! (far below the displayed digits)"""
    if n <= 400:
        v = p_none(n)
    else:
        v = sum(Fraction((-1) ** k, math.factorial(k)) for k in range(0, 31))
    return f"{float(v) * 100:.{digits}f}%"


def p_limit():
    """1/e from the alternating series to 30 terms (exact rational; error below 1/31!)"""
    return sum(Fraction((-1) ** k, math.factorial(k)) for k in range(0, 31))


def _shuffles():
    r = random.Random(SEED)
    out = []
    for _ in range(TRIALS):
        p = list(range(N))
        r.shuffle(p)
        out.append(tuple(p))
    return out


PERM = _shuffles()                                   # PERM[j][i] = hook of coat i in shuffle j
MATCH = [sum(p[i] == i for i in range(N)) for p in PERM]
COL = [min(m, 4) for m in MATCH]                     # column index 0..4 of each shuffle's token
FINAL = [COL.count(c) for c in range(5)]             # [368, 362, 183, 67, 20]
NONE = FINAL[0]
ROOMS = (10, 100, 10_000, 1_000_000)                 # act 2: each room is a 10 x 10 grid of copies of the last
                                                     # (the first step docks 9 more panels of 10)


def counts(done):
    """tokens per column after the first `done` shuffles have landed"""
    c = [0] * 5
    for k in COL[:done]:
        c[k] += 1
    return c


def _stack():
    seen, out = [0] * 5, []
    for c in COL:
        out.append(seen[c])
        seen[c] += 1
    return out


STACK = _stack()


def stack_index(j):
    """position of shuffle j's token inside its column (0 = first to land)"""
    return STACK[j]


assert FINAL == [368, 362, 183, 67, 20] and MATCH[:3] == [1, 2, 0]
assert p_none_pct(10) == "36.79%" and all(p_none_pct(n) == "36.79%" for n in ROOMS)
