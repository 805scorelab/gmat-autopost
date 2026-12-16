"""If 4x = 28, what is x - 3?
Divide by 4: x = 7, so x - 3 = 4 (B).
Trap: C (7), stopping at x. A (3) is the number subtracted; D (25) is 28 - 3; E (31) is 28 + 3."""
def _brute():
    return [x - 3 for x in range(-100, 101) if 4 * x == 28][0]
ITEM = dict(kind="PS", choices={"A": 3, "B": 4, "C": 7, "D": 25, "E": 31}, answer="B", compute=_brute)
