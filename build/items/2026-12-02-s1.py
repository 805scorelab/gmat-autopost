"""0.4 x 25 = ? 0.4 is 4 tenths, 4 x 25 = 100, a tenth of that is 10 (B).
Trap: C (100), dropping the decimal. A (1) and D (0.1) slide the decimal the wrong way; E (4) is 4 tenths of 10."""
from fractions import Fraction as F
def _brute():
    return F(4, 10) * 25
ITEM = dict(kind="PS", choices={"A": 1, "B": 10, "C": 100, "D": F(1, 10), "E": 4}, answer="B", compute=_brute)
