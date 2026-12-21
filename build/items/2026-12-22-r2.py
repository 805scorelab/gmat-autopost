"""x - y = 3 and x^2 - y^2 = 33. What is x + y?
x^2 - y^2 = (x + y)(x - y), so 33 = (x + y) x 3 and x + y = 11 (C). (x = 7, y = 4: 49 - 16 = 33.)
Trap: D (30), subtracting 33 - 3 instead of dividing. A (3) repeats x - y; B (9) squares 3; E (36) adds 33 + 3."""
def _brute():
    sols = set()
    for k in range(-400, 401):          # y = k/4 grid; x = y + 3
        y = k / 4
        x = y + 3
        if abs(x * x - y * y - 33) < 1e-9:
            sols.add(x + y)
    assert len(sols) == 1
    return sols.pop()
ITEM = dict(kind="PS", choices={"A": 3, "B": 9, "C": 11, "D": 30, "E": 36}, answer="C", compute=_brute)
