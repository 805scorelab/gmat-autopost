"""What is 99 + 99 + 99? Each 99 is 100 - 1: 300 - 3 = 297 (C). Trap: E (303), adding the 3 instead of taking it away."""
def _brute():
    return 99 + 99 + 99
ITEM = dict(kind="PS", choices={"A": 279, "B": 287, "C": 297, "D": 299, "E": 303}, answer="C", compute=_brute)
