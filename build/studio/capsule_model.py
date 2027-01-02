"""One authoritative model for studio-capsule-v1 (the capsule machine: collect all six charms).

Each capsule holds one of N = 6 charms, each equally likely, independently. The film plays one seeded run
(Python random.Random(365), randrange(6) per capsule) until all six are found: 15 capsules, with waits for the
1st..6th new charm of 1, 1, 2, 2, 3, 6 capsules. The averages are exact: with k charms still missing, a capsule is
new with chance k/6, so the wait for the next new charm averages 6/k capsules (geometric distribution). Summed:
6/6 + 6/5 + 6/4 + 6/3 + 6/2 + 6/1 = 6 (1 + 1/2 + ... + 1/6) = 14.7 exactly.

Seed choice (disclosed): seeds 1 to 19,999 were scanned for a run of exactly 15 capsules (the nearest whole number to
the 14.7 average) whose waits rise 1, 1, 2, 2, 3, 6 like the averages 1, 1.2, 1.5, 2, 3, 6; seed 365 was the first.
The film labels it "this run". The claims rest on the exact averages, not on the run.
Verified in docs/studio/verification/studio-capsule-v1.md.
"""
import random
from fractions import Fraction

N = 6
SEED = 365
NAMES = ("star", "moon", "heart", "drop", "bolt", "leaf")


def run(seed=SEED, n=N):
    r = random.Random(seed)
    out = []
    while len(set(out)) < n:
        out.append(r.randrange(n))
    return out


DRAWS = run()                       # DRAWS[j] = charm in capsule j (0-based)
CAPS = len(DRAWS)                   # 15


def _new_flags():
    seen, flags = set(), []
    for d in DRAWS:
        flags.append(d not in seen)
        seen.add(d)
    return flags


NEW = _new_flags()                  # NEW[j] True when capsule j gives a charm not seen before
ORDER = [d for d, f in zip(DRAWS, NEW) if f]          # charms in the order they were first found


def stage_of(j):
    """which new charm (0..5) capsule j was spent waiting for"""
    return sum(NEW[:j])


def waits():
    w, c = [], 0
    for f in NEW:
        c += 1
        if f:
            w.append(c)
            c = 0
    return w


WAITS = waits()                     # [1, 1, 2, 2, 3, 6]


def found_after(j):
    """distinct charms after capsules 0..j-1 have been opened (j capsules)"""
    return len(set(DRAWS[:j]))


def mean_wait(k, n=N):
    """average capsules to find the next new charm when k of n are already found: n / (n - k)"""
    return Fraction(n, n - k)


MEANS = [mean_wait(k) for k in range(N)]               # 1, 6/5, 3/2, 2, 3, 6
TOTAL = sum(MEANS)                                     # 147/10


def p_all_in(m, n=N):
    """exact chance that m capsules show all n charms (inclusion-exclusion)"""
    from math import comb
    return sum(Fraction((-1) ** i * comb(n, i) * (n - i) ** m, n ** m) for i in range(n + 1))


assert CAPS == 15 and WAITS == [1, 1, 2, 2, 3, 6], (CAPS, WAITS)
assert TOTAL == Fraction(147, 10)
assert [float(x) for x in MEANS] == [1.0, 1.2, 1.5, 2.0, 3.0, 6.0]
assert sum(MEANS[:4]) == Fraction(57, 10) and MEANS[5] == 6
