"""What is the sum of the digits of 10^20 - 1?
10^20 is 1 followed by 20 zeros; take away 1 and every zero becomes a 9: twenty 9s. 20 x 9 = 180 (C).
Trap: D (189), counting 21 digits (the digits of 10^20) instead of 20. A (20) counts the digits; B (171) uses 19
nines; E (200) multiplies by 10."""
def _brute():
    return sum(int(c) for c in str(10 ** 20 - 1))
ITEM = dict(kind="PS", choices={"A": 20, "B": 171, "C": 180, "D": 189, "E": 200}, answer="C", compute=_brute)
