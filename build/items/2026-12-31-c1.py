"""2^x + 2^x + 2^x + 2^x = 2^20. What is x?
Four equal terms: 4 x 2^x = 2^2 x 2^x = 2^(x + 2) = 2^20, so x = 18 (C).
Check by numbers: 4 x 2^18 = 1,048,576 = 2^20.
Trap A (5: reading the sum as 2^(4x), so 4x = 20). D 19 doubles only once (2 x 2^x); B 16 and E 20 fit nothing."""
def _brute():
    s = [x for x in range(0, 41) if 4 * 2 ** x == 2 ** 20]
    assert len(s) == 1 and 4 * 2 ** 18 == 1048576 == 2 ** 20
    return s[0]
ITEM = dict(kind="PS", choices={"A": 5, "B": 16, "C": 18, "D": 19, "E": 20}, answer="C", compute=_brute)
