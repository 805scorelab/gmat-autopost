"""How many perfect squares are there from 1 to 200, inclusive?
1, 4, 9, ..., 196 = 14 x 14; 15 x 15 = 225 is past 200. So 14 (C).
Trap: D (15), taking one more square than fits (15 x 15 = 225 > 200). A (10), B (13), E (20) are slips."""
def _brute():
    return sum(1 for n in range(1, 201) if int(n ** 0.5) ** 2 == n)
ITEM = dict(kind="PS", choices={"A": 10, "B": 13, "C": 14, "D": 15, "E": 20}, answer="C", compute=_brute)
