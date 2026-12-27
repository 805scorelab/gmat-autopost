# Verification: studio-cake-v1 (31 Pieces, Moser's circle problem)

Claims on screen and in the narration:
1. One straight cut between every pair of n candles on the rim gives 1, 2, 4, 8, 16 pieces for n = 1..5, and 31 (not 32) for n = 6.
2. A cut adds one piece each time it reaches an earlier cut (a crossing) and one when it reaches the far rim, so
   pieces = 1 (the cake) + 15 (cuts) + 15 (crossings) = 31 for 6 candles.
3. 10 candles: 1 + 45 + 210 = 256 pieces, not 512.
Assumption (and how the film meets it): no three cuts meet at one point. The film's candles are deliberately irregular
(angles 95, 291, 202, 335, 154, 40 degrees, plus 313.3, 219.6, 64.8, 120.7 for the finale); evenly spaced candles would
give only 30 pieces for 6 (three cuts through the centre), checked below. Model: build/studio/cake_model.py; the film's
counter is 1 + the number of crossing/rim events the knife has passed (build/studio/cake_v1.py), and a raster tracking of
the 6-candle cake asserts that every split produces exactly one new piece and that the final 31 pieces have causes
1 cake / 15 cut / 15 crossing.

## Computed checks

Method 1: the closed form C(n,4) + C(n,2) + 1 and the doubling comparison.
Method 2: exact geometry of the film's candle positions: count crossings strictly inside, check no three cuts are
concurrent (margin to a third cut), and count faces with Euler's formula for the planar graph (vertices = candles +
crossings; edges = chord segments + rim arcs; inner faces = E - V + 1).
Method 3: incremental knife simulation in cut order: pieces += crossings with earlier cuts + 1 per cut.

```python
import math
from fractions import Fraction
from itertools import combinations

def moser(n):
    return math.comb(n, 4) + math.comb(n, 2) + 1

assert [moser(n) for n in range(1, 11)] == [1, 2, 4, 8, 16, 31, 57, 99, 163, 256]
assert [2 ** (n - 1) for n in range(1, 7)] == [1, 2, 4, 8, 16, 32]
assert moser(6) == 1 + 15 + 15 == 31 and moser(10) == 1 + 45 + 210 == 256 and 2 ** 9 == 512

def pt(a):
    r = math.radians(a)
    return (math.cos(r), math.sin(r))

def cross(p, q, r, s):
    d = (q[0] - p[0]) * (s[1] - r[1]) - (q[1] - p[1]) * (s[0] - r[0])
    if abs(d) < 1e-12:
        return None
    u = ((r[0] - p[0]) * (s[1] - r[1]) - (r[1] - p[1]) * (s[0] - r[0])) / d
    v = ((r[0] - p[0]) * (q[1] - p[1]) - (r[1] - p[1]) * (q[0] - p[0])) / d
    if 1e-9 < u < 1 - 1e-9 and 1e-9 < v < 1 - 1e-9:
        return (p[0] + u * (q[0] - p[0]), p[1] + u * (q[1] - p[1]))
    return None

def analyse(angles):
    P = [pt(a) for a in angles]
    n = len(P)
    segs = [(P[i], P[j]) for i, j in combinations(range(n), 2)]
    X = {}
    for a, b in combinations(range(len(segs)), 2):
        x = cross(*segs[a], *segs[b])
        if x is not None:
            X[(a, b)] = x
    # margin: distance from every crossing to every third chord
    margin = 9.0
    for (a, b), x in X.items():
        for c, (e, f) in enumerate(segs):
            if c in (a, b):
                continue
            ex, ey = f[0] - e[0], f[1] - e[1]
            t = max(0, min(1, ((x[0] - e[0]) * ex + (x[1] - e[1]) * ey) / (ex * ex + ey * ey)))
            margin = min(margin, math.hypot(x[0] - e[0] - t * ex, x[1] - e[1] - t * ey))
    # Euler: V = n + crossings (all distinct when margin > 0), E = sum(crossings on chord + 1) + n arcs
    on = [0] * len(segs)
    for (a, b) in X:
        on[a] += 1
        on[b] += 1
    V = n + len(X)
    E = sum(k + 1 for k in on) + n
    faces = E - V + 1
    # knife simulation in the film's cut order: candle k cuts to every earlier candle
    done, pieces = [], 1
    for k in range(1, n):
        for j in range(k):
            p, q = P[k], P[j]
            pieces += sum(1 for (r, s) in done if cross(p, q, r, s) is not None) + 1
            done.append((p, q))
    return len(segs), len(X), margin, faces, pieces

A6 = [95.0, 291.0, 202.0, 335.0, 154.0, 40.0]
A10 = A6 + [313.3, 219.6, 64.8, 120.7]
for m in range(1, 7):
    cuts, xs, margin, faces, pieces = analyse(A6[:m])
    assert faces == pieces == moser(m), (m, faces, pieces)
cuts, xs, margin, faces, pieces = analyse(A6)
assert (cuts, xs, faces, pieces) == (15, 15, 31, 31) and margin > 0.15, margin
cuts, xs, margin, faces, pieces = analyse(A10)
assert (cuts, xs, faces, pieces) == (45, 210, 256, 256) and margin > 0.006, margin
print("10 candles:", faces, "faces (Euler) =", pieces, "pieces (knife); margin", round(margin, 4))
```

Evenly spaced candles break the assumption (three diagonals of a regular hexagon meet at the centre), which is why the
film spaces them irregularly. Counted with exact concurrent crossings merged:

```python
import math
from itertools import combinations
P = [(round(math.cos(math.radians(60 * i)), 12), round(math.sin(math.radians(60 * i)), 12)) for i in range(6)]
segs = list(combinations(range(6), 2))
def inter(a, b):
    (p, q), (r, s) = (P[a[0]], P[a[1]]), (P[b[0]], P[b[1]])
    d = (q[0] - p[0]) * (s[1] - r[1]) - (q[1] - p[1]) * (s[0] - r[0])
    if abs(d) < 1e-12:
        return None
    u = ((r[0] - p[0]) * (s[1] - r[1]) - (r[1] - p[1]) * (s[0] - r[0])) / d
    v = ((r[0] - p[0]) * (q[1] - p[1]) - (r[1] - p[1]) * (q[0] - p[0])) / d
    if 1e-9 < u < 1 - 1e-9 and 1e-9 < v < 1 - 1e-9:
        return (round(p[0] + u * (q[0] - p[0]), 9), round(p[1] + u * (q[1] - p[1]), 9))
pts = {}
for a, b in combinations(segs, 2):
    x = inter(a, b)
    if x is not None:
        pts.setdefault(x, set()).update([a, b])
V = 6 + len(pts)
E = sum(1 + sum(1 for x, c in pts.items() if s in c) for s in segs) + 6
assert E - V + 1 == 30
print("regular hexagon:", E - V + 1, "pieces")
```

Ledger causes (method 3 by cause): every split is caused either by reaching an earlier cut (15 crossings for 6 candles,
one per set of 4 candles, C(6,4) = 15) or by reaching the far rim (one per cut, C(6,2) = 15); the raster tracking in
cake_v1.tracking() asserts the same split per piece on the rendered geometry.

## Sources
- OEIS A000127, "Maximum number of regions obtained by joining n points around a circle by straight lines":
  1, 2, 4, 8, 16, 31, 57, 99, 163, 256, ...; a(n) = C(n,4) + C(n,2) + 1. https://oeis.org/A000127
- Wolfram MathWorld, "Circle Division by Chords": g(n) = C(n,4) + C(n,2) + 1 when no three chords are internally
  concurrent; the terms depart from 2^(n-1) at n = 6. https://mathworld.wolfram.com/CircleDivisionbyChords.html
- Wikipedia, "Dividing a circle into areas" (Moser's circle problem). https://en.wikipedia.org/wiki/Dividing_a_circle_into_areas
