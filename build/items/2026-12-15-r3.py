"""The product of any 3 consecutive positive integers must be divisible by which of the following?
In any 3 consecutive integers one is a multiple of 3 and at least one is even, so the product is a multiple of 6 (C).
Test 1 x 2 x 3 = 6: it is not divisible by 4, 5, 9 or 12, so none of those MUST divide the product.
Trap: E (12), from products like 2 x 3 x 4 = 24; 1 x 2 x 3 = 6 breaks it."""
CH = {"A": 4, "B": 5, "C": 6, "D": 9, "E": 12}
def _brute():
    prods = [n * (n + 1) * (n + 2) for n in range(1, 2001)]
    ok = [v for v in CH.values() if all(p % v == 0 for p in prods)]
    assert len(ok) == 1
    return ok[0]
ITEM = dict(kind="PS", choices=CH, answer="C", compute=_brute)
