"""A jar holds only red and blue marbles. What fraction of the marbles are red?
(1) There are 12 more blue marbles than red ones. (2) The ratio of blue to red marbles is 5 to 3.
(1): 3 red, 15 blue gives 1/6; 12 red, 24 blue gives 1/3. Not sufficient.
(2): blue = 5k, red = 3k, red fraction = 3k / 8k = 3/8 for every k. Sufficient. Answer B.
Trap: C (both together), feeling the actual counts are needed; a fraction needs only the ratio."""
from fractions import Fraction
ITEM = dict(kind="DS", answer="B",
            worlds=lambda: ((r, b) for r in range(1, 80) for b in range(1, 80)),
            target=lambda c: Fraction(c[0], c[0] + c[1]),
            s1=lambda c: c[1] - c[0] == 12,
            s2=lambda c: 3 * c[1] == 5 * c[0])
