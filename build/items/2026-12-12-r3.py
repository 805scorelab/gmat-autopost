"""How many integers from 1 to 100 are divisible by 3 or 5? Multiples of 3: 33; of 5: 20; of both (15): 6.
33 + 20 - 6 = 47 (B). Trap: D (53), adding 33 + 20 and counting 15, 30, ..., 90 twice. A (40), C (50), E (60) slips."""
def _brute():
    return sum(1 for n in range(1, 101) if n % 3 == 0 or n % 5 == 0)
ITEM = dict(kind="PS", choices={"A": 40, "B": 47, "C": 50, "D": 53, "E": 60}, answer="B", compute=_brute)
