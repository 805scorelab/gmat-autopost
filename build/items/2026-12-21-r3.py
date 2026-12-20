"""n is an odd integer. Which of the following must be even?
(A) n + 2 (B) 3n (C) n^2 + 1 (D) 2n + 1 (E) n^3
Pick n = 1: 3, 3, 2, 3, 1. Only C is even. Always: odd x odd = odd, plus 1 = even. Answer C.
Trap: D (2n + 1), the 2n part is even but adding 1 makes it odd."""
FS = {"A": lambda n: n + 2, "B": lambda n: 3 * n, "C": lambda n: n * n + 1, "D": lambda n: 2 * n + 1, "E": lambda n: n ** 3}
def _brute():
    always = [k for k, f in FS.items() if all(f(n) % 2 == 0 for n in range(-999, 1000, 2))]
    assert len(always) == 1
    return always[0]
ITEM = dict(kind="PS", choices={k: k for k in FS}, answer="C", compute=_brute)
