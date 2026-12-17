"""What is 3/4 of 36? 36 / 4 = 9, then 3 x 9 = 27 (D). Trap: A (9), stopping at one quarter."""
from fractions import Fraction
def _brute():
    return Fraction(3, 4) * 36
ITEM = dict(kind="PS", choices={"A": 9, "B": 12, "C": 24, "D": 27, "E": 48}, answer="D", compute=_brute)
