# Verification: studio-odds-v1 (the chocolate box: odd numbers build squares)

Claims on screen and in the narration:
1. The first ten odd numbers are 1, 3, 5, ..., 19. Each arrives as an L of chocolates (1, 3, 5, ... pieces) that wraps
   the square already in the box; after k of them the box is a k x k square, so the running totals read 1, 4, 9, 16,
   ..., 100 and 1 + 3 + 5 + ... + 19 = 100 = 10 x 10.
2. Turning the 10 x 10 box 45 degrees, its horizontal rows hold 1, 2, 3, ..., 10, ..., 3, 2, 1 chocolates (the
   anti-diagonals), and their sum is again 100; the row running totals read 1, 3, 6, ..., 55, 64, ..., 100.
3. The first hundred odd numbers (1 to 199) add up to 100 x 100 = 10,000.

Model: build/studio/odds_model.py. The film reads every count from it; qc.json display checks compare the HUD and
labels with counts of the chocolates actually drawn (settled cells) every frame.

## Computed checks

Method 1: direct enumeration: build each L as a set of grid cells and count; add odd numbers one by one; count the
cells on each anti-diagonal of the grid.
Method 2: exact algebra (sympy): the closed forms sum_{k=1}^{n} (2k - 1) = n^2 and
sum_{k=1}^{n} k + sum_{k=1}^{n-1} k = n^2, and the telescoping identity k^2 - (k - 1)^2 = 2k - 1.

```python
import sympy as sp

# Method 1: enumeration
N = 10
seen = set()
for k in range(1, N + 1):
    L = {(i, j) for i in range(k) for j in range(k) if max(i, j) == k - 1}
    assert len(L) == 2 * k - 1 and not (L & seen)
    seen |= L
    assert seen == {(i, j) for i in range(k) for j in range(k)}        # the L's fill a k x k square exactly
    assert len(seen) == k * k
assert sum(range(1, 20, 2)) == 100 and list(range(1, 20, 2))[-1] == 19 and len(range(1, 20, 2)) == 10
totals, s = [], 0
for o in range(1, 20, 2):
    s += o
    totals.append(s)
assert totals == [1, 4, 9, 16, 25, 36, 49, 64, 81, 100]
rows = [sum(1 for i in range(N) for j in range(N) if i + j == d) for d in range(2 * N - 1)]
assert rows == [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1] and sum(rows) == 100
run, s = [], 0
for r in rows:
    s += r
    run.append(s)
assert run[9] == 55 and run[10] == 64 and run[-1] == 100
assert sum(range(1, 200, 2)) == 10000 and len(range(1, 200, 2)) == 100

# Method 2: algebra
k, n = sp.symbols("k n", integer=True, positive=True)
assert sp.simplify(sp.summation(2 * k - 1, (k, 1, n)) - n ** 2) == 0
assert sp.simplify(sp.summation(k, (k, 1, n)) + sp.summation(k, (k, 1, n - 1)) - n ** 2) == 0
assert sp.expand(k ** 2 - (k - 1) ** 2) == 2 * k - 1
assert sp.summation(2 * k - 1, (k, 1, 100)) == 10000

import sys, pathlib
sys.path.insert(0, str(pathlib.Path("build/studio").resolve()))
import odds_model as OM                                                  # the film's model agrees
assert [OM.total(j) for j in range(1, 11)] == totals and OM.rows() == rows and OM.total(100) == 10000
```

## Sources

- cut-the-knot (A. Bogomolny), "Sum of Odd Numbers": formula (1) "1 + 3 + 5 + ... + (2N - 1) = N²", proved by induction
  and by counting, and N(N + 1)/2 + (N - 1)N/2 = N² (the up-and-down count 1 + 2 + ... + N + ... + 2 + 1).
  https://www.cut-the-knot.org/Curriculum/Algebra/NSquared.shtml
- The Mathematical Gazette (Cambridge University Press), "Developing new picture proofs that the sums of the first n odd
  integers are squares" (2023): the L-shaped (gnomon) picture proof is the classical one.
  https://cambridge.org/core/journals/mathematical-gazette/article/developing-new-picture-proofs-that-the-sums-of-the-first-n-odd-integers-are-squares/6B0F55C5036E9C7A4621294F9A4244A8
