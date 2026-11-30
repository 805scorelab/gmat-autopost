"""Four friends, Ana, Ben, Cy and Dee, sit in a row of 4 seats. Ana must sit in an end seat. How many seatings?
Ana: 2 end seats. The other 3 fill the 3 seats left in 3 x 2 x 1 = 6 ways. 2 x 6 = 12 (B).
Trap: D (24), all 4! seatings, ignoring the rule. A (6) forgets Ana has 2 ends; C (18) and E (48) are 3 x 6 and 2 x 24."""
from itertools import permutations
def _brute():
    return sum(1 for p in permutations("ABCD") if p[0] == "A" or p[-1] == "A")
ITEM = dict(kind="PS", choices={"A": 6, "B": 12, "C": 18, "D": 24, "E": 48}, answer="B", compute=_brute)
