"""30 is what percent of 40? 30 / 40 = 3/4 = 75% (C).
Trap: E (133 1/3%), dividing 40 by 30 (the wrong way round). A (10%) is the difference 40 - 30 read as a percent,
B (25%) is the missing part 10 / 40, D (120%) is a plain distractor."""
from fractions import Fraction as F
def _brute():
    return F(30, 40) * 100
ITEM = dict(kind="PS", choices={"A": 10, "B": 25, "C": 75, "D": 120, "E": F(400, 3)}, answer="C", compute=_brute)
