"""How many positive divisors does 72 have?
72 = 2^3 x 3^2, so a divisor is 2^a 3^b with a in 0..3 and b in 0..2: (3 + 1)(2 + 1) = 12 (D).
Check by listing pairs: 1x72, 2x36, 3x24, 4x18, 6x12, 8x9: six pairs, 12 divisors.
Trap A (6, multiplying the exponents 3 x 2 and forgetting the zero power, or counting pairs as divisors).
B 8, C 9 and E 18 match no correct count."""
def _brute():
    return sum(1 for d in range(1, 73) if 72 % d == 0)
assert (3 + 1) * (2 + 1) == 12 and 2 ** 3 * 3 ** 2 == 72
ITEM = dict(kind="PS", choices={"A": 6, "B": 8, "C": 9, "D": 12, "E": 18}, answer="D", compute=_brute)
