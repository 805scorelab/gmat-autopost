"""What is 2,300 / 25? Trick: dividing by 25 is the same as multiplying by 4 and dividing by 100 (25 = 100 / 4).
2,300 x 4 = 9,200, and 9,200 / 100 = 92 (C).
Check: 25 x 92 = 25 x 90 + 25 x 2 = 2,250 + 50 = 2,300.
Trap: E (920), dividing by 10 instead of 100 after multiplying by 4. A (9.2) moves the decimal one place too far;
B (52) and D (98) are near misses."""
from fractions import Fraction as F
def _brute():
    n = 0
    while 25 * n < 2300:
        n += 1
    assert 25 * n == 2300
    return n
ITEM = dict(kind="PS", choices={"A": F(92, 10), "B": 52, "C": 92, "D": 98, "E": 920}, answer="C", compute=_brute)
