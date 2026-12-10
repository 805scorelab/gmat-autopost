"""What is 7! / 5!? 7! / 5! = 7 x 6 = 42 (D): everything from 5 down cancels.
Trap: A (2), 7 - 5 = 2 treated as 2!. B (7/5) divides the 7 and 5 only; C (35) multiplies 7 x 5; E (120) is 5!."""
import math
from fractions import Fraction
def _brute():
    return math.factorial(7) // math.factorial(5)
ITEM = dict(kind="PS", choices={"A": 2, "B": Fraction(7, 5), "C": 35, "D": 42, "E": 120}, answer="D", compute=_brute)
