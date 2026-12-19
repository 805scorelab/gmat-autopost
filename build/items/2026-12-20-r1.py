"""When the positive integer n is divided by 5, the remainder is 3. What is the remainder when n^2 is divided by 5?
Trick: pick the smallest n that works, n = 3. n^2 = 9, and 9 leaves 4 when divided by 5 (D). Check: n = 8, 64 leaves 4.
Why it always works: n = 5k + 3, n^2 = 25k^2 + 30k + 9, and 9 leaves 4.
Trap: E (9), squaring the remainder and forgetting to divide by 5 again. C (3) copies the old remainder; A and B fail
the n = 3 test."""
def _brute():
    rems = {(n * n) % 5 for n in range(1, 5000) if n % 5 == 3}
    assert len(rems) == 1
    return rems.pop()
ITEM = dict(kind="PS", choices={"A": 1, "B": 2, "C": 3, "D": 4, "E": 9}, answer="D", compute=_brute)
