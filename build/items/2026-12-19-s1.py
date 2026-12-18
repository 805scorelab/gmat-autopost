"""What is 25% of 48? 25% is one quarter, 48 / 4 = 12 (B). Trap: D (24), taking half instead of a quarter."""
from fractions import Fraction
def _brute():
    return Fraction(25, 100) * 48
ITEM = dict(kind="PS", choices={"A": 4, "B": 12, "C": 16, "D": 24, "E": 36}, answer="B", compute=_brute)
