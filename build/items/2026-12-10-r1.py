"""How many multiples of 7 are between 100 and 200? Count up to 200: 200 / 7 = 28 rem 4, so 28. Count up to 99:
99 / 7 = 14 rem 1, so 14. 28 - 14 = 14 (B). (First 105 = 7 x 15, last 196 = 7 x 28: 15th to 28th is 14 numbers.)
Trap: A (13), (196 - 105) / 7 = 13, forgetting to count both ends. C (15), D (16) off-by-one slips; E (28) counts
from 0."""
def _brute():
    return sum(1 for n in range(101, 200) if n % 7 == 0)
ITEM = dict(kind="PS", choices={"A": 13, "B": 14, "C": 15, "D": 16, "E": 28}, answer="B", compute=_brute)
