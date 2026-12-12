"""If 2x + 3 = 17, what is x? Subtract 3: 2x = 14, halve: x = 7 (D).
Trap: E (10), halving 17 + 3 = 20 instead of subtracting 3. A, B, C are slips."""
def _brute():
    return [x for x in range(-100, 101) if 2 * x + 3 == 17][0]
ITEM = dict(kind="PS", choices={"A": 4, "B": 5, "C": 6, "D": 7, "E": 10}, answer="D", compute=_brute)
