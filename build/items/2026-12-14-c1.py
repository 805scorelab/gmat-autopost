"""After a 20% discount, a jacket costs $80. What was the original price?
80 is 80% of the original: original = 80 / 0.8 = 100 (C).
Trap: B (96), adding 20% of 80 back (80 + 16): the 20% was taken from the original price, not from 80.
A (64) takes 20% off again; D (104) and E (120) are slips (E adds 20% of 100 to 100)."""
from fractions import Fraction
def _brute():
    # search whole-dollar prices whose 20%-off price is 80
    return next(p for p in range(1, 1000) if Fraction(p) * Fraction(80, 100) == 80)
ITEM = dict(kind="PS", choices={"A": 64, "B": 96, "C": 100, "D": 104, "E": 120}, answer="C", compute=_brute)
