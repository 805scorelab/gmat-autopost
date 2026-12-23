"""A team of 5 picks a captain and a vice-captain (two different people). How many ways?
5 choices for captain, then 4 for vice-captain: 5 x 4 = 20 (B). Order matters: Ana captain with Ben vice is not
the same as Ben captain with Ana vice. Trap: A (10), counting unordered pairs C(5, 2)."""
from itertools import permutations
def _brute():
    return sum(1 for _ in permutations(range(5), 2))
ITEM = dict(kind="PS", choices={"A": 10, "B": 20, "C": 25, "D": 60, "E": 120}, answer="B", compute=_brute)
