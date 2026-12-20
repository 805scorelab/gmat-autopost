"""What is 25 x 16? 25 x 4 = 100, and 16 = 4 x 4, so 100 x 4 = 400 (D). Trap: C (375), 25 x 15 stopping one 25 short."""
def _brute():
    return 25 * 16
ITEM = dict(kind="PS", choices={"A": 300, "B": 350, "C": 375, "D": 400, "E": 425}, answer="D", compute=_brute)
