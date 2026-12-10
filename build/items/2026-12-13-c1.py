"""What is the average (arithmetic mean) of x, y and z?
(1) x + y + z = 24: average = 24 / 3 = 8. Sufficient.
(2) x + z = 2y: the sum is 3y, so the average is y, but y can be anything (1, 1, 1 gives 1; 2, 4, 6 gives 4).
Not sufficient. Answer A. Trap: D, reading "the average is y" from (2) as a number."""
from fractions import Fraction
R = range(-6, 13)
ITEM = dict(kind="DS", answer="A",
            worlds=lambda: ((x, y, z) for x in R for y in R for z in R),
            target=lambda c: Fraction(sum(c), 3),
            s1=lambda c: sum(c) == 24,
            s2=lambda c: c[0] + c[2] == 2 * c[1])
