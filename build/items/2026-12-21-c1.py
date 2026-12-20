"""x and y are nonzero numbers. Is xy > 0?
(1) x > 0: y can be positive (xy > 0) or negative (xy < 0). Not sufficient.
(2) x/y > 0: x and y have the same sign, so xy > 0. Sufficient. Answer B.
Trap: C, adding (1) when (2) already fixes the sign of the product."""
from fractions import Fraction as F
VALS = [F(n, d) for n in range(-12, 13) if n for d in (1, 2, 3)]
ITEM = dict(kind="DS", answer="B",
            worlds=lambda: ((x, y) for x in VALS for y in VALS),
            target=lambda w: w[0] * w[1] > 0,
            s1=lambda w: w[0] > 0,
            s2=lambda w: w[0] / w[1] > 0)
