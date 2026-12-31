"""One authoritative model for studio-benford-v1 (Benford's law for powers of 2 and 3).

The leading digit of b^n is d exactly when d * 10^k <= b^n < (d + 1) * 10^k, i.e. when the fractional part of
n * log10(b) lies in [log10 d, log10(d + 1)). On a dial where the number x (1 <= x < 10) sits at log10(x) of a turn,
multiplying by b turns the pointer log10(b) of a turn, and the pocket the pointer lands in IS the leading digit.
Every count, label and angle in the film comes from these functions (exact integers for digits and counts).
"""
import math

N = 1000
LOG2 = math.log10(2)
LOG3 = math.log10(3)


def lead(n, b=2):
    """leading digit of b^n, exact (integer string)"""
    return int(str(b ** n)[0])


LEAD2 = [lead(n, 2) for n in range(N)]
LEAD3 = [lead(n, 3) for n in range(N)]


def counts(leads, m):
    """counts[d] for d = 1..9 among the first m numbers"""
    c = [0] * 10
    for d in leads[:m]:
        c[d] += 1
    return c


FINAL2 = counts(LEAD2, N)          # [_, 301, 176, 125, 97, 79, 69, 56, 52, 45]
FINAL3 = counts(LEAD3, N)          # [_, 300, 177, 123, 98, 79, 66, 59, 52, 46]
assert FINAL2[1] == 301 and FINAL3[1] == 300 and sum(FINAL2) == N


def turn_of(n, b=2):
    """pointer position (fraction of a turn) for b^n: the fractional part of log10(b^n), exact digit-consistent"""
    s = str(b ** n)
    # log10 of the mantissa from the first 17 digits (double precision); exact at the boundaries 1, 2, 4, 8
    m = int(s[:17]) / 10 ** (min(17, len(s)) - 1)
    return math.log10(m)


def pocket_of_turn(u):
    """the pocket (1..9) a turn fraction u in [0, 1) falls in"""
    d = int(10 ** u + 1e-12)
    return min(9, max(1, d))


def mantissa_text(n, b=2, keep=7):
    """the number for the ticker: full if short, else the first digits and its length"""
    s = str(b ** n)
    if len(s) <= 9:
        return s, None
    return s[:keep], len(s)


for _n in range(N):
    assert pocket_of_turn(turn_of(_n, 2)) == LEAD2[_n], _n
    assert pocket_of_turn(turn_of(_n, 3)) == LEAD3[_n], _n
