"""How many two-digit numbers have digits that add up to 5? Tens digit t from 1 to 5, units 5 - t:
14, 23, 32, 41, 50. Five numbers (C).
Trap: B (4), forgetting 50 (a units digit of 0 is allowed). D (6) adds 05, which is not a two-digit number.
A (3) and E (10) are counting slips."""
def _brute():
    return sum(1 for n in range(10, 100) if n // 10 + n % 10 == 5)
ITEM = dict(kind="PS", choices={"A": 3, "B": 4, "C": 5, "D": 6, "E": 10}, answer="C", compute=_brute)
