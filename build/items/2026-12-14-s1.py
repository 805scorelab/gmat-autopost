"""What is the remainder when 100 is divided by 7? 7 x 14 = 98, so 100 = 98 + 2: remainder 2 (B).
Trap: A (1), stopping at 7 x 14 = 98 and miscounting; C (3), D (4), E (6) are slips (E: 7 x 13 = 91 leaves 9, not 6)."""
def _brute():
    return 100 % 7
ITEM = dict(kind="PS", choices={"A": 1, "B": 2, "C": 3, "D": 4, "E": 6}, answer="B", compute=_brute)
