"""(2 + 4 + 6 + ... + 100) - (1 + 3 + 5 + ... + 99) = ?
Pair them: (2 - 1) + (4 - 3) + ... + (100 - 99). Fifty pairs, each worth 1: 50 (C).
Check: 2,550 - 2,500 = 50.
Trap: A (0), thinking the two lists cancel. B (1) is one pair only; D (100) is the last number; E (2,550) is the even sum."""
def _brute():
    return sum(range(2, 101, 2)) - sum(range(1, 100, 2))
ITEM = dict(kind="PS", choices={"A": 0, "B": 1, "C": 50, "D": 100, "E": 2550}, answer="C", compute=_brute)
