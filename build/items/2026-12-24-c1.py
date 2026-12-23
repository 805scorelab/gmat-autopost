"""Pens come only in packs of 3 and packs of 5. What is the largest number of pens you cannot buy exactly?
Buyable: 3, 5, 6, 8, 9, 10, then 11 = 8 + 3, 12 = 9 + 3, 13 = 10 + 3, and every number after adds 3 to one of three
consecutive buyable numbers, so all n >= 8 work. Not buyable: 1, 2, 4, 7. Largest: 7 (B).
Check: 3 x 5 - 3 - 5 = 7 (the two-pack formula, for coprime pack sizes).
Trap: A (4), stopping at the first gap instead of the last."""
def _brute():
    ok = {a * 3 + b * 5 for a in range(60) for b in range(40)}
    return max(n for n in range(1, 150) if n not in ok)
ITEM = dict(kind="PS", choices={"A": 4, "B": 7, "C": 8, "D": 11, "E": 15}, answer="B", compute=_brute)
