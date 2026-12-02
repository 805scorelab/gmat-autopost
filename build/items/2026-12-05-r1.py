"""Two cyclists start 60 km apart and ride toward each other, one at 12 km/h and one at 18 km/h. After how many
hours do they meet?
Hand solution: the gap closes at 12 + 18 = 30 km per hour, so 60 / 30 = 2 hours (B).
Trap: E (10), subtracting the speeds (18 - 12 = 6, 60 / 6 = 10): that is for riders going the same way.
D (5) uses only the slower rider (60 / 12); C (3) and A (1) fit nothing."""
from fractions import Fraction as F
def _brute():
    # step minute by minute until the positions meet
    a, b, t = F(0), F(60), 0
    while a < b:
        a += F(12, 60); b -= F(18, 60); t += 1
    assert a == b
    return F(t, 60)
ITEM = dict(kind="PS", choices={"A": 1, "B": 2, "C": 3, "D": 5, "E": 10}, answer="B", compute=_brute)
