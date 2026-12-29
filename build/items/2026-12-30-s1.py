"""x and y are positive integers with xy = 24 and x - y = 5. What is x + y?
Factor pairs of 24: (24, 1), (12, 2), (8, 3), (6, 4). Only 8 - 3 = 5, so x + y = 11 (C).
Check by algebra: (x + y)^2 = (x - y)^2 + 4xy = 25 + 96 = 121, so x + y = 11.
Trap B (10, the pair 6 and 4, nearest to a square root guess). A 9, D 13 and E 14 (12 + 2) fit no pair with difference 5."""
def _brute():
    s = {x + y for x in range(1, 25) for y in range(1, 25) if x * y == 24 and x - y == 5}
    assert len(s) == 1 and 25 + 4 * 24 == 11 ** 2
    return s.pop()
ITEM = dict(kind="PS", choices={"A": 9, "B": 10, "C": 11, "D": 13, "E": 14}, answer="C", compute=_brute)
