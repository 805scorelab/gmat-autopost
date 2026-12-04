"""What is 65 x 65? Trick for squares ending in 5: 6 x 7 = 42, then write 25: 4,225 (C).
Check: (60 + 5)^2 = 3,600 + 600 + 25 = 4,225.
Trap: A (3,625), 6 x 6 = 36 then 25. B 4,025, D 4,250, E 4,325 are near misses."""
def _brute():
    return sum(65 for _ in range(65))
ITEM = dict(kind="PS", choices={"A": 3625, "B": 4025, "C": 4225, "D": 4250, "E": 4325}, answer="C", compute=_brute)
