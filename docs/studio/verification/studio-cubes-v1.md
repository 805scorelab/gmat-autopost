# Verification record: studio-cubes-v1 (Cubes That Make a Square)

Claims on screen and in the narration:
1. 1 + 8 + 27 + 64 = 100 = 10^2 ("One hundred. Ten squared.").
2. 10 = 1 + 2 + 3 + 4 (the side of the square is the sum of the cube sizes).
3. Each cube n splits into n layers of n x n that exactly fill the L-shaped border of width n around the square of
   side 1 + 2 + ... + (n-1); for even n one layer splits into two n x n/2 halves. Running squares 1, 9, 36, 100.
4. 1^3 + 2^3 + ... + 10^3 = 55^2 = 3,025, and 55 = 1 + 2 + ... + 10 ("Up to ten cubes? Fifty-five squared.").
5. Intermediate HUD lines in the flood: 1^3 + ... + k^3 = T(k)^2 for k = 5..10 (225, 441, 784, 1296, 2025, 3025).
No statistics, no assumptions beyond whole unit cubes. The identity holds for every n (Nicomachus's theorem).

## Computed checks

Method 1, exact arithmetic; method 2, building the square cell by cell from the film's layer plan and checking every
cell is covered exactly once (an independent constructive count, not the formula).

```python
from fractions import Fraction
T = lambda n: n * (n + 1) // 2
assert 1 + 8 + 27 + 64 == 100 == 10 ** 2 == T(4) ** 2
assert 1 + 2 + 3 + 4 == 10
assert sum(k ** 3 for k in range(1, 11)) == 3025 == 55 ** 2 and T(10) == 55 == sum(range(1, 11))
for k, v in zip(range(5, 11), (225, 441, 784, 1296, 2025, 3025)):
    assert sum(i ** 3 for i in range(1, k + 1)) == v == T(k) ** 2
# general identity for n up to 2000, exact; and the gnomon area n * (2 T(n-1) + n) = n^3
for n in range(1, 2001):
    assert sum(i ** 3 for i in range(1, n + 1)) == Fraction(n * (n + 1), 2) ** 2
    assert n * (2 * T(n - 1) + n) == n ** 3 == T(n) ** 2 - T(n - 1) ** 2
print("method 1 ok")
```

```python
# method 2: the layer plan the film animates (copied from build/studio/cubes_v1.py slab_plan), filled cell by cell
T = lambda n: n * (n + 1) // 2
def slab_plan(n):
    a = T(n - 1)
    plan = [[(a, a, n, n)]]
    for m in range(a // n):
        plan.append([(a, a - n * (m + 1), n, n)])
        plan.append([(a - n * (m + 1), a, n, n)])
    if len(plan) < n:
        h = n // 2
        plan.append([(a, 0, n, h), (0, a, h, n)])
    return plan
cells = {(0, 0)}
squares = []
for n in range(2, 56):
    plan = slab_plan(n)
    assert len(plan) == n                                   # exactly n layers from cube n
    for lay in plan:
        assert sum(w * h for _, _, w, h in lay) == n * n     # each layer is n x n cubes
        for x0, y0, w, h in lay:
            for x in range(x0, x0 + w):
                for y in range(y0, y0 + h):
                    assert (x, y) not in cells               # no overlap
                    cells.add((x, y))
    S = T(n)
    assert cells == {(x, y) for x in range(S) for y in range(S)}   # a full S x S square, no gaps
    squares.append(len(cells))
assert squares[:3] == [9, 36, 100] and squares[8] == 3025
print("method 2 ok")
```

## Sources
- Wikipedia, "Squared triangular number" (https://en.wikipedia.org/wiki/Squared_triangular_number), checked
  23 Dec 2026: "the sum of the first n cubes is the square of the nth triangular number", called Nicomachus's theorem
  after Nicomachus of Gerasa (Introduction to Arithmetic, ch. 20).
- PlanetMath, "Nicomachus' theorem" (https://planetmath.org/nicomachustheorem), checked 23 Dec 2026: "The sum of the
  cubes of the first n integers is equal to the square of the nth triangular number", with an algebraic proof.
- The L-shaped layer arrangement is the classical gnomon argument; the film's exact placement is verified above by
  construction for n up to 55.
