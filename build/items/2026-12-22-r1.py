"""How many positive integers less than 50 have exactly 3 positive factors?
A number with exactly three factors is the square of a prime p: its factors are 1, p and p^2. Primes with p^2 < 50:
2, 3, 5, 7, giving 4, 9, 25, 49. Answer B (4).
Trap: D (7), counting every perfect square below 50 (1, 4, 9, 16, 25, 36, 49); 1 has one factor, 16 has five, 36 has nine.
A (3) misses 49; C (6) drops 1 only; E (15) counts the primes below 50."""
def _brute():
    return sum(1 for n in range(1, 50) if sum(1 for k in range(1, n + 1) if n % k == 0) == 3)
ITEM = dict(kind="PS", choices={"A": 3, "B": 4, "C": 6, "D": 7, "E": 15}, answer="B", compute=_brute)
