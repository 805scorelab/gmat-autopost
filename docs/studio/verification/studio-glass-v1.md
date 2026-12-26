# Verification: studio-glass-v1 (64 Panes, 65 Panes)

Pillar A, counterintuitive mathematics. Claims on screen and in the narration:

1. An 8 x 8 window (64 panes) is cut into four pieces: two right triangles with legs 8 and 3, two right trapezoids
   with parallel sides 5 and 3 and width 5. Moved without stretching (quarter turns and slides), the pieces fill the
   outline of a 5 x 13 window: 5 x 13 = 65.
2. The glass still has area 64. The cut edges do not form one straight line: the triangle edge leans 3 in 8 (0.375),
   the trapezoid edge 2 in 5 (0.400). Between them lies a thin parallelogram (the slit of light) of area exactly 1 pane.
3. Shears preserve area. Five shears (the Euclidean algorithm on the slit's sides (-2, 5), (-3, 8)) turn the slit into
   a 1 x 1 square: "spread out, the slit is exactly one pane".
4. With a 13 x 13 window (169 panes; pieces 5, 8, 13) the same cut gives an 8 x 21 outline, 168 panes: the pieces
   overlap by a parallelogram of area 1 ("one pane goes missing").
5. 5, 8, 13, 21 are Fibonacci numbers; F(n-1) F(n+1) - F(n)^2 = (-1)^n (Cassini's identity), so the outline is always
   off by exactly one pane, alternating gain and loss.

## Computed checks

Method A: exact rational shoelace areas of every piece, the rigid moves from build/studio/glass_model.py, and the slit
parallelogram. Method B (independent): rasterise the pieces in their final places on a fine grid and measure the
uncovered (c = 8) and doubly covered (c = 13) area numerically.

```python
from fractions import Fraction as F

def area(poly):
    s = 0
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        s += F(x0) * y1 - F(x1) * y0
    return s / 2

def rot(p, k):
    x, y = p
    for _ in range(k % 4):
        x, y = -y, x
    return (x, y)

def sq(a, b):
    c = a + b
    return {"A": [(0, 0), (c, 0), (c, a)], "C": [(0, 0), (c, a), (0, a)],
            "D": [(0, a), (b, a), (a, c), (0, c)], "B": [(b, a), (c, a), (c, c), (a, c)]}

def rect(a, b):
    c = a + b
    return {"A": [(0, 0), (c, 0), (c, a)], "B": [(c, 0), (c + b, 0), (c + b, b), (c, a)],
            "C": [(c + b, b), (b, b), (b, b - a)], "D": [(0, 0), (b, b - a), (b, b), (0, b)]}

def match(src, dst):
    for k in range(4):
        r = [rot(p, k) for p in src]
        for p0 in dst:
            dx, dy = p0[0] - r[0][0], p0[1] - r[0][1]
            if sorted((x + dx, y + dy) for x, y in r) == sorted(dst):
                return k, (dx, dy)
    return None

for a, b, gain in ((3, 5, 1), (5, 8, -1)):
    c = a + b
    S, R = sq(a, b), rect(a, b)
    assert sum(area(p) for p in S.values()) == c * c                   # pieces tile the square
    assert all(match(S[k], R[k]) is not None for k in S)               # rigid moves, quarter turns only
    assert all(area(S[k]) == area(R[k]) for k in S)
    assert b * (c + b) - c * c == gain                                 # 65 - 64 = +1 ; 168 - 169 = -1
    par = [(0, 0), (b, b - a), (c + b, b), (c, a)]                     # the slit / overlap parallelogram
    assert abs(area(par)) == 1
    # slopes of the two edges that meet along the "diagonal"
    if c == 8:
        assert (F(a, c), F(b - a, b)) == (F(3, 8), F(2, 5)) and float(F(3, 8)) == .375 and float(F(2, 5)) == .4

# claim 3: the shear chain keeps area 1 at every step and ends on a unit square
u, v = (-2, 5), (-3, 8)
det = lambda u, v: u[0] * v[1] - u[1] * v[0]
chain = []
while not (0 in u and 0 in v and abs(det(u, v)) == 1 and sorted(map(abs, u + v)) == [0, 0, 1, 1]):
    if v[0] ** 2 + v[1] ** 2 >= u[0] ** 2 + u[1] ** 2:
        for s in (F(1, 4), F(1, 2), F(3, 4)):                         # every intermediate frame of the shear
            assert abs(det(u, (v[0] - s * u[0], v[1] - s * u[1]))) == 1
        v = (v[0] - u[0], v[1] - u[1])
    else:
        for s in (F(1, 4), F(1, 2), F(3, 4)):
            assert abs(det((u[0] - s * v[0], u[1] - s * v[1]), v)) == 1
        u = (u[0] - v[0], u[1] - v[1])
    chain.append((u, v))
    assert abs(det(u, v)) == 1
assert len(chain) == 5

# claim 5: Cassini over the first 40 Fibonacci numbers
fib = [0, 1]
for _ in range(40):
    fib.append(fib[-1] + fib[-2])
assert all(fib[n - 1] * fib[n + 1] - fib[n] ** 2 == (-1) ** n for n in range(1, 40))
assert fib[5:9] == [5, 8, 13, 21]
```

```python
# Method B: rasterise the placed pieces (vertical rectangle) and measure gap / overlap numerically
import numpy as np

def placed(a, b):
    c = a + b
    R = {"A": [(0, 0), (c, 0), (c, a)], "B": [(c, 0), (c + b, 0), (c + b, b), (c, a)],
         "C": [(c + b, b), (b, b), (b, b - a)], "D": [(0, 0), (b, b - a), (b, b), (0, b)]}
    return R, c + b, b

def inside(poly, X, Y):
    m = np.ones(X.shape, bool)
    n = len(poly)
    sgn = 0
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        cr = (x1 - x0) * (Y - y0) - (y1 - y0) * (X - x0)
        m &= cr >= 0
    return m

for a, b, want in ((3, 5, 1.0), (5, 8, -1.0)):
    R, Wd, Ht = placed(a, b)
    step = 1 / 600
    xs = np.arange(step / 2, Wd, step)
    ys = np.arange(step / 2, Ht, step)
    X, Y = np.meshgrid(xs, ys)
    cov = sum(inside(p, X, Y).astype(np.int8) for p in R.values())
    gap = (cov == 0).sum() * step * step
    over = (cov >= 2).sum() * step * step
    measured = gap - over
    assert abs(measured - want) < 0.02, (a, b, gap, over)
    assert abs((cov.sum() * step * step) - (a + b) ** 2) < 0.05     # glass area unchanged (64, 169)
```

## Sources

- Chessboard paradox (Lewis Carroll's 64 = 65 dissection, Fibonacci generalisation): https://en.wikipedia.org/wiki/Chessboard_paradox
- Cassini and Catalan identities, F(n-1)F(n+1) - F(n)^2 = (-1)^n: https://en.wikipedia.org/wiki/Cassini_and_Catalan_identities
- Cut the Knot, Cassini's Identity (proof and the dissection): https://www.cut-the-knot.org/arithmetic/algebra/CassinisIdentity.shtml
- Torsten Sillke, Geometrical Paradox (collection, history of the 64/65 puzzle): https://www.math.uni-bielefeld.de/~sillke/PUZZLES/jigsaw-paradox.html
- The Mathematical Gazette, "Fibonacci numbers and Cassini's identity": https://cambridge.org/core/journals/mathematical-gazette/article/10633-fibonacci-numbers-and-cassinis-identity/5E7A4CD24EDA06A769F51A4989BCAEA8

The film's numbers are all computed in build/studio/glass_model.py from these definitions; nothing is quoted from the
sources beyond the identity itself.
