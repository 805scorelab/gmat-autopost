"""What is the sum of the first 20 positive odd integers (1 + 3 + 5 + ... + 39)?
The sum of the first n odd numbers is n squared: 20 x 20 = 400 (C). (1 = 1, 1 + 3 = 4, 1 + 3 + 5 = 9 ...)
Trap: D (420) = 20 x 21, the sum of the first 20 even numbers. A (200), B (380), E (800) are slips."""
def _brute():
    return sum(range(1, 40, 2))
ITEM = dict(kind="PS", choices={"A": 200, "B": 380, "C": 400, "D": 420, "E": 800}, answer="C", compute=_brute)
