"""How many two-digit numbers have digits that add up to 9? The tens digit can be 1 to 9 and then the units digit is
forced (9 minus it): 18, 27, 36, 45, 54, 63, 72, 81, 90 = 9 (C).
Trap: D (10), counting 09 (or tens digits 0 to 9), which is not a two-digit number. A (7), B (8), E (18) slips."""
def _brute():
    return sum(1 for n in range(10, 100) if sum(map(int, str(n))) == 9)
ITEM = dict(kind="PS", choices={"A": 7, "B": 8, "C": 9, "D": 10, "E": 18}, answer="C", compute=_brute)
