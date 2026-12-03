"""A group of 6 people; each person shakes hands exactly once with every other person. How many handshakes?
Hand solution: person 1 shakes 5 new hands, person 2 4 new, then 3, 2, 1: 5 + 4 + 3 + 2 + 1 = 15 (B).
Same as 6 x 5 / 2 = 15: 6 x 5 counts every handshake twice (once from each side).
Trap: D (30), 6 x 5 not halved. E (36) is 6 x 6 (shaking your own hand). A (12) and C (21) fit no method.
Brute force: count unordered pairs of distinct people."""
from itertools import combinations
def _brute():
    return sum(1 for _ in combinations(range(6), 2))
ITEM = dict(kind="PS", choices={"A": 12, "B": 15, "C": 21, "D": 30, "E": 36}, answer="B", compute=_brute)
