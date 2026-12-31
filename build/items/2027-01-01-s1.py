"""Positive integers x and y satisfy 3x + 2y = 17. How many pairs (x, y) are there?
2y = 17 - 3x must be even and positive, so x is odd and 3x < 17: x = 1, 3, 5 give y = 7, 4, 1. Three pairs (B).
Check another way: y = (17 - 3x) / 2 steps down by 3 as x steps up by 2, from (1, 7) to (5, 1): 7, 4, 1.
Trap C (4, also counting x = 7, y = -2: forgetting that y must be positive). A 2, D 5 and E 8 match no correct count."""
def _brute():
    return sum(1 for x in range(1, 18) for y in range(1, 18) if 3 * x + 2 * y == 17)
assert [(x, (17 - 3 * x) // 2) for x in (1, 3, 5)] == [(1, 7), (3, 4), (5, 1)]
ITEM = dict(kind="PS", choices={"A": 2, "B": 3, "C": 4, "D": 5, "E": 8}, answer="B", compute=_brute)
