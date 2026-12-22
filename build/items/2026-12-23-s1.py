"""What is 15% of 60? 10% of 60 is 6 and 5% is half of that, 3, so 15% is 6 + 3 = 9 (C). Trap: A (6), stopping at 10%."""
def _brute():
    return round(60 * 15 / 100, 9)
ITEM = dict(kind="PS", choices={"A": 6, "B": 7.5, "C": 9, "D": 12, "E": 15}, answer="C", compute=_brute)
