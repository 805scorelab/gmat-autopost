"""What is the sum of all two-digit positive integers (10 to 99)?
There are 90 of them; evenly spaced, so the average is (10 + 99) / 2 = 54.5; 90 x 54.5 = 4,905 (C).
Check: 1 + ... + 99 = 4,950, minus 1 + ... + 9 = 45, gives 4,905.
Trap: D (4,950), the sum from 1 to 99, which includes the one-digit numbers. A (4,860) = 90 x 54;
B (4,895) subtracts 55 (1 to 10); E (5,050) is 1 to 100."""
def _brute():
    return sum(range(10, 100))
ITEM = dict(kind="PS", choices={"A": 4860, "B": 4895, "C": 4905, "D": 4950, "E": 5050}, answer="C", compute=_brute)
