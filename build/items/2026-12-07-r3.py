"""What is 51 x 49? Trick: (50 + 1)(50 - 1) = 50^2 - 1^2 = 2,500 - 1 = 2,499 (D).
Trap: E (2,501), adding the 1 instead of subtracting. A 2,401 (49^2), B 2,449, C 2,491 are near misses."""
def _brute():
    return sum(51 for _ in range(49))
ITEM = dict(kind="PS", choices={"A": 2401, "B": 2449, "C": 2491, "D": 2499, "E": 2501}, answer="D", compute=_brute)
