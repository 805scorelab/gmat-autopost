"""How many integers from 1 to 1,000 are divisible by both 4 and 6?
Divisible by both 4 and 6 means divisible by their least common multiple, 12 (not 24).
1,000 / 12 = 83.3, so 83 multiples (12 x 83 = 996) (B).
Trap: A (41), multiples of 24 = 4 x 6. C (166) is multiples of 6; D (250) multiples of 4; E (333) multiples of 3."""
def _brute():
    return sum(1 for n in range(1, 1001) if n % 4 == 0 and n % 6 == 0)
ITEM = dict(kind="PS", choices={"A": 41, "B": 83, "C": 166, "D": 250, "E": 333}, answer="B", compute=_brute)
