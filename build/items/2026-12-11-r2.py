"""If x + 1/x = 3, what is x^2 + 1/x^2? Square both sides: x^2 + 2 + 1/x^2 = 9, so x^2 + 1/x^2 = 7 (B).
(The middle term is x times 1/x, twice: 2.) Trap: C (9), squaring 3 and forgetting the middle term. A (5) subtracts 4,
D (11) adds 2, E (6) is 2 x 3. Brute force: solve x^2 - 3x + 1 = 0 numerically for both roots."""
import math
def _brute():
    vals = set()
    for x in ((3 + math.sqrt(5)) / 2, (3 - math.sqrt(5)) / 2):
        assert abs(x + 1 / x - 3) < 1e-12
        vals.add(round(x * x + 1 / (x * x), 9))
    assert len(vals) == 1
    v = vals.pop()
    return int(v) if v == int(v) else v
ITEM = dict(kind="PS", choices={"A": 5, "B": 7, "C": 9, "D": 11, "E": 6}, answer="B", compute=_brute)
