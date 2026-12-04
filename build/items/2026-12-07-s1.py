"""Half of 2^10? 2^10 / 2 = 2^(10 - 1) = 2^9 (= 512) (B).
Trap: A (2^5), halving the exponent; 2^5 = 32, far less than 512. C (1^10 = 1), D (4^5 = 2^10, not half),
E (2^20, squaring)."""
def _brute():
    return 2 ** 10 // 2
ITEM = dict(kind="PS", choices={"A": 2 ** 5, "B": 2 ** 9, "C": 1 ** 10, "D": 4 ** 5, "E": 2 ** 20}, answer="B", compute=_brute)
