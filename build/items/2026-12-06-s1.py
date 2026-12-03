"""Least common multiple of 6 and 8? Multiples of 8: 8, 16, 24; 24 = 6 x 4, so the LCM is 24 (C).
Trap: E (48), multiplying 6 x 8; that is a common multiple but not the least. A (12) is not a multiple of 8,
B (14) is 6 + 8, D (36) is not a multiple of 8."""
def _brute():
    return next(n for n in range(1, 1000) if n % 6 == 0 and n % 8 == 0)
ITEM = dict(kind="PS", choices={"A": 12, "B": 14, "C": 24, "D": 36, "E": 48}, answer="C", compute=_brute)
