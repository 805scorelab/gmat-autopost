"""What is 15% of 60?
10% of 60 is 6, 5% is half of that, 3, so 15% is 6 + 3 = 9 (C).
Trap: E (15), reading the percent as the answer; A (6) is only 10%; B (7.5) and D (10) are slips."""
from fractions import Fraction
def _brute():
    v = Fraction(15, 100) * 60
    return int(v)
ITEM = dict(kind="PS", choices={"A": 6, "B": 7.5, "C": 9, "D": 10, "E": 15}, answer="C", compute=_brute)
