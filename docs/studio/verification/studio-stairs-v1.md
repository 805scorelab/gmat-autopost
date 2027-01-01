# Verification: studio-stairs-v1 (the taxi staircase: 2 km however small the blocks, the diagonal is 1.41 km)

Claims on screen and in the narration:
1. A square district 1 km by 1 km. A taxi that drives only on the streets from one corner to the opposite corner,
   always right or up, drives exactly 2 km, whatever the size of the blocks.
2. With 1, 2, 4, ..., 256 blocks per side the staircase route has 1, 2, 4, ..., 256 steps and is always 2 km long.
3. Refining: each outer corner piece (an L with arms of half a step) turns over onto the inside; the same pieces are
   reused, so the length cannot change.
4. The route's farthest point from the diagonal is step / sqrt 2: 707, 354, 177, 88, 44, 22, 11, 5.5 and 2.8 m
   ("under three meters" at 256 steps).
5. Dropping every horizontal piece straight down covers the bottom edge exactly once (1 km); sliding every vertical
   piece to the right covers the right edge exactly once (1 km): 1 + 1 = 2 km.
6. The diagonal is sqrt 2 = 1.414 km ("1.41 km"); the difference 2 - sqrt 2 = 0.586 km ("586 m") stays at every step:
   the routes approach the diagonal as closely as you like while their length never approaches its length.
Assumptions stated on screen: a perfect square grid, the taxi drives only right or up along streets.

Model: build/studio/stairs_model.py. The film draws every route from it and its qc.json display checks compare the
HUD (steps, route length, distance from the diagonal, the dropped-piece counters) with the model on every frame.

## Computed checks

Method 1: exact rational arithmetic on the model's own vertex lists (Fraction), plus the exact closed forms.
Method 2: an independent construction by repeated 180-degree turns of the outer corner pieces (floating point,
numpy), measuring the polyline length, its distance to the diagonal by dense sampling, and the projections.

```python
import math, sys, pathlib
from fractions import Fraction
import numpy as np
sys.path.insert(0, str(pathlib.Path("build/studio").resolve()))
import stairs_model as SM

# Method 1: exact
for n in SM.LEVELS:
    P = SM.route_exact(n)
    assert P[0] == (0, 0) and P[-1] == (1, 1)
    segs = list(zip(P, P[1:]))
    assert all(a[0] == b[0] or a[1] == b[1] for a, b in segs)             # axis-parallel: streets only
    assert all(b[0] >= a[0] and b[1] >= a[1] for a, b in segs)             # right or up only
    L = sum(abs(b[0] - a[0]) + abs(b[1] - a[1]) for a, b in segs)
    assert L == 2 and SM.length(n) == 2
    hx = sum(b[0] - a[0] for a, b in segs)                                  # horizontal pieces cover the bottom edge
    vy = sum(b[1] - a[1] for a, b in segs)
    assert hx == 1 and vy == 1
    # inner corners on the diagonal, outer corners s/sqrt2 away (squared distance = s^2/2 exactly)
    s = Fraction(1, n)
    d2 = max((x - y) ** 2 / 2 for x, y in P)
    assert d2 == s * s / 2
    assert abs(SM.off_m(n) - 1000 * math.sqrt(d2)) < 1e-9
labels = [SM.off_label(n) for n in SM.LEVELS]
assert labels == ["707 m", "354 m", "177 m", "88 m", "44 m", "22 m", "11 m", "5.5 m", "2.8 m"], labels
assert SM.off_m(256) < 3
assert f"{SM.DIAG:.2f}" == "1.41" and f"{SM.GAP_M:.0f}" == "586"

# Method 2: build by turning corners, measure numerically
def refine(P):
    """P alternates start, outer corner, inner corner, ...; turn every outer L by 180 degrees"""
    out = [P[0]]
    for i in range(0, len(P) - 1, 2):
        a, c, b = np.array(P[i]), np.array(P[i + 1]), np.array(P[i + 2])   # a -> outer corner c -> b
        m1, m2 = (a + c) / 2, (c + b) / 2
        ctr = (m1 + m2) / 2                                                  # centre of the small square
        t1, tc, t2 = (2 * ctr - q for q in (m1, c, m2))                      # 180-degree turn of the L m1-c-m2
        assert np.allclose(t1, m2) and np.allclose(t2, m1)                   # it lands on the same two ends
        # new path: a -> (corner below m1) ... as right/up steps: a, m1, tc, m2, (b[0], m2[1]), b
        out += [tuple(m1), tuple(tc), tuple(m2)]
        out += [tuple(b)]
    # keep only corners: a right/up path alternates horizontal and vertical segments
    clean = [out[0]]
    for q in out[1:]:
        if len(clean) >= 2:
            p0, p1, q2 = np.array(clean[-2]), np.array(clean[-1]), np.array(q)
            u, v = p1 - p0, q2 - p1
            if abs(u[0] * v[1] - u[1] * v[0]) < 1e-15:
                clean[-1] = q
                continue
        clean.append(q)
    return clean

P = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0)]
for n in SM.LEVELS:
    A = np.array(P)
    seg = np.diff(A, axis=0)
    assert len(seg) == 2 * n
    assert abs(np.abs(seg).sum() - 2.0) < 1e-12
    assert np.allclose(A, np.array(SM.route(n)))
    # distance to the diagonal by dense sampling of the polyline
    u = np.linspace(0, 1, 60)[:, None]
    pts = np.vstack([A[i] + u * seg[i] for i in range(len(seg))])
    dist = np.abs(pts[:, 0] - pts[:, 1]) / math.sqrt(2)
    assert abs(1000 * dist.max() - SM.off_m(n)) < 1e-6
    # drop horizontal pieces onto y = 0: the union of their x-intervals is [0, 1] with no overlap
    hs = sorted((min(a[0], b[0]), max(a[0], b[0])) for a, b in zip(A, A[1:]) if abs(a[1] - b[1]) < 1e-15)
    assert abs(hs[0][0]) < 1e-12 and abs(hs[-1][1] - 1) < 1e-12 and all(abs(p[1] - q[0]) < 1e-12 for p, q in zip(hs, hs[1:]))
    if n < 256:
        P = refine(P)
# the diagonal and the gap
assert abs(math.hypot(1, 1) - 1.41421356) < 1e-8 and abs(1000 * (2 - math.hypot(1, 1)) - 585.786) < 1e-3
print("stairs checks PASS", labels)
```

## Sources
- The diagonal (staircase) paradox: staircase curves converge uniformly to the diagonal while every one has length 2,
  so length is not preserved in the limit: Eric W. Weisstein, "Diagonal Paradox", MathWorld (Wolfram Research),
  https://mathworld.wolfram.com/DiagonalParadox.html
- Arc length of a curve is defined as the limit of inscribed polygon lengths and is only lower semicontinuous under
  uniform convergence (the reason the limit can be shorter): standard analysis; the Pythagorean diagonal of the unit
  square is sqrt 2.
- All lengths and distances are computed in the code above and in build/studio/stairs_model.py; no external
  statistic is used.
