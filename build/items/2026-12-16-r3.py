"""What is 31 x 29?
31 and 29 sit 1 either side of 30: (30 + 1)(30 - 1) = 30^2 - 1^2 = 900 - 1 = 899 (C).
Trap: D (900), squaring the middle and forgetting to subtract 1. E (901) adds the 1; A (869) and B (891) are slips."""
def _brute():
    return 31 * 29
ITEM = dict(kind="PS", choices={"A": 869, "B": 891, "C": 899, "D": 900, "E": 901}, answer="C", compute=_brute)
