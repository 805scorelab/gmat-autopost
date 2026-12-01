"""$1,000 earns 10% interest, compounded once a year, for 2 years. How much interest is earned in total?
Year 1: 10% of 1,000 = 100, balance 1,100. Year 2: 10% of 1,100 = 110. Total interest 100 + 110 = 210 (C).
Trap: B (200), simple interest (10% of 1,000 twice). A (100) is one year; D (220) is 10% of 1,100 twice;
E (1,210) is the final balance, not the interest."""
def _brute():
    bal = 1000
    for _ in range(2):
        bal = bal + bal * 10 // 100
    return bal - 1000
ITEM = dict(kind="PS", choices={"A": 100, "B": 200, "C": 210, "D": 220, "E": 1210}, answer="C", compute=_brute)
