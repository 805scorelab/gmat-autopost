"""How many positive factors does 36 have?
Factor pairs: 1x36, 2x18, 3x12, 4x9, 6x6. Five pairs, but 6 x 6 uses one number twice: 4 x 2 + 1 = 9 (D).
Prime check: 36 = 2^2 x 3^2, (2+1)(2+1) = 9.
Trap: E (10), counting 6 twice (5 pairs x 2). A (4) counts primes with repeats, B (6) and C (8) miss factors."""
def _brute():
    return sum(1 for k in range(1, 37) if 36 % k == 0)
ITEM = dict(kind="PS", choices={"A": 4, "B": 6, "C": 8, "D": 9, "E": 10}, answer="D", compute=_brute)
