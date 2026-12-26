"""How many of the integers from 1 to 60 inclusive are divisible by 4 or by 6 (or both)?
Multiples of 4: 15. Multiples of 6: 10. Both = multiples of lcm(4, 6) = 12: 5. Union 15 + 10 - 5 = 20 (B).
Trap: D (25), adding 15 + 10 and counting 12, 24, 36, 48, 60 twice. A 15 only the 4s; C 22; E 30 (multiples of 2)."""
def _brute():
    return sum(1 for n in range(1, 61) if n % 4 == 0 or n % 6 == 0)
ITEM = dict(kind="PS", choices={"A": 15, "B": 20, "C": 22, "D": 25, "E": 30}, answer="B", compute=_brute)
