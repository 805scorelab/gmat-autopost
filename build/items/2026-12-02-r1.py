"""A fair coin is tossed 3 times. What is the probability of at least one head?
Complement: P(no heads) = (1/2)^3 = 1/8, so P(at least one head) = 1 - 1/8 = 7/8 (E).
Wrong choices: B (3/8) is exactly one head (trap); A (1/8) is no heads, the complement itself; C (1/2) is one toss;
D (3/4) adds a quarter for no reason (1/2 + 1/4)."""
from fractions import Fraction as F
from itertools import product
def _brute():
    outs = list(product("HT", repeat=3))
    return F(sum(1 for o in outs if "H" in o), len(outs))
ITEM = dict(kind="PS", choices={"A": F(1, 8), "B": F(3, 8), "C": F(1, 2), "D": F(3, 4), "E": F(7, 8)}, answer="E",
            compute=_brute)
