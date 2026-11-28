"""1/8 written as a percent is? 1/8 = 0.125 = 12.5% (B). 1/2 = 50%, 1/4 = 25%,
1/8 = 12.5%. Trap: A (8%), reading the 8 in the denominator as the percent. C (18%) glues 1 and 8; D (0.125%) is the
decimal with a percent sign added; E (80%) reads 8 as 8 tenths."""
from fractions import Fraction as F
def _brute():
    return F(1, 8) * 100        # percent value
ITEM = dict(kind="PS", choices={"A": 8, "B": F(25, 2), "C": 18, "D": F(1, 8), "E": 80}, answer="B", compute=_brute)
