"""A price rises 20% and then the new price falls 20%. What is the net change from the original price?
Start 100: up 20% gives 120; down 20% of 120 (24) gives 96. Net -4% (C). Multipliers: 1.2 x 0.8 = 0.96.
Trap: A (0%), assuming +20% and -20% cancel. B -2% half the gap; D -5%; E +4% sign error."""
from fractions import Fraction as F
def _brute():
    p = F(100)
    q = p * F(120, 100) * F(80, 100)
    return int((q - p) / p * 100)
ITEM = dict(kind="PS", choices={"A": 0, "B": -2, "C": -4, "D": -5, "E": 4}, answer="C", compute=_brute)
