"""What is the reciprocal of 0.2? 0.2 = 1/5, so its reciprocal is 5 (C).
Trap: B (2), flipping the digit instead of the fraction. A (0.5), D (20) and E (0.02) are decimal-place slips."""
from fractions import Fraction as F
def _brute():
    return 1 / F(2, 10)
ITEM = dict(kind="PS", choices={"A": F(1, 2), "B": 2, "C": 5, "D": 20, "E": F(2, 100)}, answer="C", compute=_brute)
