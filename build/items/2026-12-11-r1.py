"""How many three-digit numbers have only odd digits? Each of the 3 places can be 1, 3, 5, 7 or 9: 5 x 5 x 5 = 125 (B).
Trap: D (450), the count of odd three-digit numbers (only the last digit odd). A (100), C (225) and E (500) are slips
(5 x 5 x 4, 9 x 5 x 5, 5 x 100)."""
def _brute():
    return sum(1 for n in range(100, 1000) if all(int(c) % 2 for c in str(n)))
ITEM = dict(kind="PS", choices={"A": 100, "B": 125, "C": 225, "D": 450, "E": 500}, answer="B", compute=_brute)
