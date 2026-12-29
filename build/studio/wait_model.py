"""One authoritative model for studio-wait-v1 (How long until heads, heads?).

Fair coin, independent flips. A game for pattern P (HH or HT) flips until the last two flips are P; its length is the
number of flips. Theory: E[HH] = 6, E[HT] = 4 (both pairs have probability 1/4 at any given position).
The film shows a seeded sample of N games per lane; every chip, column, counter and average on screen comes from
GAMES below. Exact rational arithmetic for the means.
"""
from fractions import Fraction as F
import random

N = 500                     # games per lane
SEED = 56                   # disclosed in docs/studio/verification/studio-wait-v1.md
PATS = ("HH", "HT")


def play(rng, pat):
    s = ""
    while not s.endswith(pat):
        s += "H" if rng.random() < .5 else "T"
    return s


def games(seed=SEED, n=N):
    rng = random.Random(seed)
    out = {p: [] for p in PATS}
    for _ in range(n):                  # interleave so both lanes draw from one stream
        for p in PATS:
            out[p].append(play(rng, p))
    return out


GAMES = games()


def mean(p, k=None):
    g = GAMES[p][:k] if k is not None else GAMES[p]
    return F(sum(len(s) for s in g), len(g))


def expected_markov(pat):
    """exact expected length by first-step analysis on states = longest prefix of pat matched (0, 1)"""
    # E0 = 1 + 1/2 E(next0 on H) + 1/2 E(next0 on T); solve the 2x2 linear system exactly
    def nxt(state, c):
        s = pat[:state] + c
        for k in range(min(len(s), 2), -1, -1):
            if s.endswith(pat[:k]) and k <= len(pat):
                if k == 2 and s.endswith(pat):
                    return 2
                if k < 2:
                    return k
        return 0
    # unknowns E0, E1; E2 = 0
    a = [[F(0)] * 2 for _ in range(2)]
    b = [F(1), F(1)]
    for st in (0, 1):
        a[st][st] += 1
        for c in "HT":
            ns = nxt(st, c)
            if ns < 2:
                a[st][ns] -= F(1, 2)
    det = a[0][0] * a[1][1] - a[0][1] * a[1][0]
    e0 = (b[0] * a[1][1] - a[0][1] * b[1]) / det
    return e0


def expected_overlap(pat):
    """Conway / autocorrelation formula: sum of 2^k over k where the k-prefix equals the k-suffix"""
    return sum(2 ** k for k in range(1, len(pat) + 1) if pat[:k] == pat[-k:])


if __name__ == "__main__":
    for p in PATS:
        g = GAMES[p]
        print(p, expected_markov(p), expected_overlap(p), float(mean(p)), max(map(len, g)), g[:3])
