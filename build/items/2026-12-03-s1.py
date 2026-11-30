"""125% of 80 = ? 125% = 100% + 25%: 80 + a quarter of 80 (20) = 100 (C).
Trap: D (105), adding 25 instead of 25% of 80. B (96) is 120% of 80; A (85) and E (125) misuse the 25 and the 125."""
from fractions import Fraction as F
def _brute():
    return F(125, 100) * 80
ITEM = dict(kind="PS", choices={"A": 85, "B": 96, "C": 100, "D": 105, "E": 125}, answer="C", compute=_brute)
