"""What is 48 / 0.5? Dividing by one half doubles: 48 x 2 = 96 (B). Trap: A (24), halving instead of doubling."""
def _brute():
    return round(48 / 0.5, 9)
ITEM = dict(kind="PS", choices={"A": 24, "B": 96, "C": 9.6, "D": 240, "E": 480}, answer="B", compute=_brute)
