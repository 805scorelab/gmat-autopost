"""What is the units digit of 7^20?
Units digits of powers of 7 cycle with length 4: 7, 9, 3, 1. 20 is a multiple of 4, so 7^20 ends like 7^4 = 2401: 1 (A).
Trap: D (7), assuming every power of 7 ends in 7. B 3 and E 9 are other steps of the cycle; C 5 never appears."""
def _brute():
    return pow(7, 20) % 10
ITEM = dict(kind="PS", choices={"A": 1, "B": 3, "C": 5, "D": 7, "E": 9}, answer="A", compute=_brute)
