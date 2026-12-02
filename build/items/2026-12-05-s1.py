"""(-2)^4 = ? (-2)(-2) = 4, 4(-2) = -8, -8(-2) = 16 (D). An even power of a negative number is positive.
Trap: A (-16), keeping the minus sign as if it were -(2^4). B (-8) and C (8) stop at the third power; E (32) is 2^5."""
def _brute():
    v = 1
    for _ in range(4):
        v *= -2
    return v
ITEM = dict(kind="PS", choices={"A": -16, "B": -8, "C": 8, "D": 16, "E": 32}, answer="D", compute=_brute)
