"""What is the sum of the integers from 1 to 50, inclusive?
Hand solution: pair 1 + 50, 2 + 49, ..., 25 + 26: 25 pairs of 51, so 25 x 51 = 1,275 (C). Same as 50 x 51 / 2.
Wrong choices: E (2,550) is 50 x 51, forgetting to halve (trap); D (2,500) is 50 x 50; B (1,250) is 25 x 50, pairs
summing to 50; A (1,225) is the sum from 1 to 49."""
def _brute():
    t = 0
    for n in range(1, 51):
        t += n
    return t
ITEM = dict(kind="PS", choices={"A": 1225, "B": 1250, "C": 1275, "D": 2500, "E": 2550}, answer="C", compute=_brute)
