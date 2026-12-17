"""If x + 1/x = 3, what is x^2 + 1/x^2?
Square both sides: x^2 + 2 + 1/x^2 = 9 (the middle term is 2 * x * 1/x = 2), so x^2 + 1/x^2 = 7 (B).
Trap: D (9), squaring each term and forgetting the middle 2. A (6) doubles 3; C (8) and E (11) are slips.
Independent check: x = (3 + sqrt 5)/2 solves x^2 - 3x + 1 = 0; evaluate directly (both roots give 7)."""
import math
def _brute():
    vals = []
    for x in ((3 + math.sqrt(5)) / 2, (3 - math.sqrt(5)) / 2):
        assert math.isclose(x + 1 / x, 3)
        vals.append(x * x + 1 / (x * x))
    assert math.isclose(vals[0], vals[1])
    return round(vals[0], 9)
ITEM = dict(kind="PS", choices={"A": 6, "B": 7, "C": 8, "D": 9, "E": 11}, answer="B", compute=_brute)
