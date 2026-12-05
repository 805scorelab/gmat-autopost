"""Data Sufficiency. Is the median of the three numbers 3, 7 and x greater than 5? (x is a real number.)
(1) x > 6: if 6 < x <= 7 the median is x (> 6); if x > 7 the median is 7. Always greater than 5. Sufficient.
(2) x < 9: x = 0 gives median 3 (no); x = 8 gives median 7 (yes). Not sufficient.
Answer A. Trap: C, combining the statements when (1) alone already answers the question."""
from fractions import Fraction as F
ITEM = dict(kind="DS", answer="A",
            worlds=lambda: (F(a, 4) for a in range(-80, 81)),
            target=lambda x: sorted([3, 7, x])[1] > 5,
            s1=lambda x: x > 6,
            s2=lambda x: x < 9)
