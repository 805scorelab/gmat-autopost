"""How many zeros does 25! end with? Each trailing zero needs a 10 = 2 x 5, and 2s are plentiful, so count the 5s:
25/5 = 5 multiples of 5 (5, 10, 15, 20, 25), and 25 = 5 x 5 gives one extra 5: 5 + 1 = 6 (C).
Trap: B (5), counting multiples of 5 but missing the second 5 inside 25. A (2), D (10), E (25) are slips."""
import math
def _brute():
    s = str(math.factorial(25))
    return len(s) - len(s.rstrip("0"))
ITEM = dict(kind="PS", choices={"A": 2, "B": 5, "C": 6, "D": 10, "E": 25}, answer="C", compute=_brute)
