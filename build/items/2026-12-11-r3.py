"""What is the average of the even numbers 2, 4, 6, ..., 100? Evenly spaced, so average = (first + last) / 2 =
(2 + 100) / 2 = 51 (C). Trap: B (50), half of 100. A (49), D (52) slips; E (2,550) is the sum, not the average."""
from fractions import Fraction as F
def _brute():
    xs = list(range(2, 101, 2))
    return F(sum(xs), len(xs))
ITEM = dict(kind="PS", choices={"A": 49, "B": 50, "C": 51, "D": 52, "E": 2550}, answer="C", compute=_brute)
