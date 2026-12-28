"""What is the remainder when 2^50 is divided by 7?
Powers of 2 leave 2, 4, 1, 2, 4, 1, ... on division by 7 (2^3 = 8 = 7 + 1), a cycle of 3. 50 = 3 x 16 + 2, so
2^50 leaves the same remainder as 2^2: 4 (C). Trap B (2, from 2^1 or a last-digit guess). A 1 is the cycle end
(2^48), D 5 and E 6 fit no step."""
from fractions import Fraction as F
def _brute():
    return pow(2, 50) % 7          # Python integers are exact: 1,125,899,906,842,624 % 7
ITEM = dict(kind="PS", choices={"A": 1, "B": 2, "C": 4, "D": 5, "E": 6}, answer="C", compute=_brute)
