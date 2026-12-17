"""What is the remainder when 4^21 is divided by 5?
4 is one less than 5, so 4 leaves remainder -1: odd powers leave -1, which is 4; even powers leave 1.
21 is odd, so the remainder is 4 (E). Pattern check: 4, 16, 64, 256 end in 4, 6, 4, 6 (remainders 4, 1, 4, 1).
Trap: B (1), the even-power remainder. A (0) assumes 4^21 is a multiple of 5; C and D fit no power of 4."""
def _brute():
    return pow(4, 21) % 5
ITEM = dict(kind="PS", choices={"A": 0, "B": 1, "C": 2, "D": 3, "E": 4}, answer="E", compute=_brute)
