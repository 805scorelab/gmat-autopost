"""What is 0.5% of 200? 1% of 200 is 2, so 0.5% is half of that: 1 (B).
Trap: D (100), reading 0.5% as 0.5 (half of 200). A (0.1), C (10), E (2.5) are slips."""
from fractions import Fraction
def _brute():
    return Fraction(5, 1000) * 200
ITEM = dict(kind="PS", choices={"A": Fraction(1, 10), "B": 1, "C": 10, "D": 100, "E": Fraction(5, 2)}, answer="B", compute=_brute)
