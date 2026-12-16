"""How many positive factors does 72 have?
72 = 2^3 x 3^2. A factor picks a power of 2 (0 to 3: 4 ways) and a power of 3 (0 to 2: 3 ways): 4 x 3 = 12 (D).
Trap: B (6), multiplying the exponents 3 x 2 without adding 1 to each. A (5) adds the exponents; C (9) is a slip;
E (72) is the number itself."""
def _brute():
    return sum(1 for d in range(1, 73) if 72 % d == 0)
ITEM = dict(kind="PS", choices={"A": 5, "B": 6, "C": 9, "D": 12, "E": 72}, answer="D", compute=_brute)
