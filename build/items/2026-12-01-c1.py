"""A bag holds 3 red and 2 blue marbles. Two marbles are drawn at random, one after the other, without replacement.
What is the probability that both are red?
Hand solution: first red 3/5, second red given the first was red 2/4, product 6/20 = 3/10 (B).
Check by counting pairs: C(3,2) = 3 red pairs out of C(5,2) = 10 pairs, 3/10.
Wrong choices: C (9/25) is 3/5 x 3/5, putting the first marble back (trap); A (1/10) is both blue; D (1/2) is the
second draw alone (2/4); E (3/5) is the first draw alone."""
from fractions import Fraction as F
from itertools import permutations
def _brute():
    bag = ["R1", "R2", "R3", "B1", "B2"]
    draws = list(permutations(bag, 2))           # ordered draws without replacement, all equally likely
    good = sum(1 for a, b in draws if a[0] == "R" and b[0] == "R")
    return F(good, len(draws))
ITEM = dict(kind="PS", choices={"A": F(1, 10), "B": F(3, 10), "C": F(9, 25), "D": F(1, 2), "E": F(3, 5)},
            answer="B", compute=_brute)
