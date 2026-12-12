"""If 2^x = 10, what is 2^(x + 2)? 2^(x + 2) = 2^x * 2^2 = 10 * 4 = 40 (D). No need to find x.
Trap: A (12), adding 2 to 10. B (20) multiplies by 2 only; E (100) squares 10; C (30) is a slip."""
import math
def _brute():
    x = math.log2(10)
    return round(2 ** (x + 2), 9)
ITEM = dict(kind="PS", choices={"A": 12, "B": 20, "C": 30, "D": 40, "E": 100}, answer="D", compute=_brute)
