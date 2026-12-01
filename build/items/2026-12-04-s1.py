"""20% of 20% of 500 = ? 20% of 500 = 100, and 20% of 100 = 20 (B).
Trap: D (100), stopping after the first 20%. A (10), C (40) and E (200) halve, double or add the two percents."""
from fractions import Fraction as F
def _brute():
    return F(20, 100) * F(20, 100) * 500
ITEM = dict(kind="PS", choices={"A": 10, "B": 20, "C": 40, "D": 100, "E": 200}, answer="B", compute=_brute)
