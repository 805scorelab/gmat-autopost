"""x is an integer and |x - 4| < 3. How many values can x take?
|x - 4| < 3 means -3 < x - 4 < 3, so 1 < x < 7 (strict at both ends): x = 2, 3, 4, 5, 6. Five values (C).
Check another way: the integers within distance 3 of 4 are 4 itself and 1 and 2 steps either side: 1 + 2 x 2 = 5
(distance exactly 3, x = 1 or 7, is excluded by the strict sign).
Trap E (7, counting 1 and 7 as if the sign were <=). A 3, B 4 and D 6 match no correct count."""
def _brute():
    return sum(1 for x in range(-50, 51) if abs(x - 4) < 3)
assert [x for x in range(-50, 51) if abs(x - 4) < 3] == [2, 3, 4, 5, 6]
ITEM = dict(kind="PS", choices={"A": 3, "B": 4, "C": 5, "D": 6, "E": 7}, answer="C", compute=_brute)
