"""What is 11 x 47? Trick for x 11 with a two-digit number: split the digits, 4 _ 7, put their sum in the middle:
4 + 7 = 11, so write 1 and carry 1 to the 4: 517 (D).
Check: 47 x 10 + 47 = 470 + 47 = 517.
Trap: E (4,117), writing the sum 11 in the middle without carrying. A (417), B (447), C (507) are near misses."""
def _brute():
    return sum(47 for _ in range(11))
ITEM = dict(kind="PS", choices={"A": 417, "B": 447, "C": 507, "D": 517, "E": 4117}, answer="D", compute=_brute)
