"""Is the positive integer n divisible by 6?
(1) n is divisible by 3.  (2) n^2 is divisible by 4.
(1): n = 3 (no), n = 6 (yes). Not sufficient.
(2): n^2 divisible by 4 means n is even (an odd n has an odd square). n = 2 (no), n = 6 (yes). Not sufficient.
Together: n is a multiple of 3 and of 2, so of 6. Sufficient. Answer C.
Trap: B, reading (2) as "n is divisible by 4" and then guessing; or E, testing only n = 3 and n = 2."""
ITEM = dict(kind="DS", answer="C",
            worlds=lambda: range(1, 500),
            target=lambda n: n % 6 == 0,
            s1=lambda n: n % 3 == 0,
            s2=lambda n: (n * n) % 4 == 0)
