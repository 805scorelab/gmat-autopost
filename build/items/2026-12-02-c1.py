"""Is the integer n odd? (1) n^2 + n is even. (2) n^2 + 3 is even.
(1) n^2 + n = n(n + 1), a product of two consecutive integers, is always even: odd n and even n both fit. Not sufficient.
(2) n^2 + 3 even means n^2 is odd, so n is odd: a definite yes. Sufficient. Answer B.
Trap: C (statements together) or D (reading (1) as information); (1) is true for every integer."""
ITEM = dict(kind="DS", answer="B",
            worlds=lambda: (n for n in range(-60, 61)),
            target=lambda n: n % 2 == 1,
            s1=lambda n: (n * n + n) % 2 == 0,
            s2=lambda n: (n * n + 3) % 2 == 0)
