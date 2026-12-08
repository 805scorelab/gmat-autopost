"""What is the smallest prime number? 2 (B): its only factors are 1 and 2.
Trap: A (1), 1 has only one factor, so it is not prime. C (3) is the smallest odd prime; D (5), E (9) slips
(9 = 3 x 3 is not prime)."""
def _brute():
    return min(n for n in range(1, 20) if n > 1 and all(n % d for d in range(2, n)))
ITEM = dict(kind="PS", choices={"A": 1, "B": 2, "C": 3, "D": 5, "E": 9}, answer="B", compute=_brute)
