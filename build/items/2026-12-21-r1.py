"""How many zeros are at the end of 2^10 x 5^12?
Each trailing zero is one factor 10 = 2 x 5. There are ten 2s and twelve 5s, so ten pairs: 10 zeros (B).
2^10 x 5^12 = 10^10 x 5^2 = 25 followed by ten zeros.
Trap: C (12), counting the fives and forgetting each zero needs a two. D (22) adds the exponents; A and E fail."""
def _brute():
    s = str(2 ** 10 * 5 ** 12)
    return len(s) - len(s.rstrip("0"))
ITEM = dict(kind="PS", choices={"A": 2, "B": 10, "C": 12, "D": 22, "E": 120}, answer="B", compute=_brute)
