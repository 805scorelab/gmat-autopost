# Verification: studio-snap-v1 (The Broken Breadstick)

Pillar C, probability and chance. Claims on screen and in the narration (a stick of length 1 broken at two points
chosen independently and uniformly at random):

1. The three pieces make a triangle exactly when every piece is shorter than half the stick (triangle inequality:
   a < b + c with a + b + c = 1 means a < 1/2). A failed snap: one piece over half, and the other two leave a gap.
2. Viviani: in an equilateral triangle of height 1, the three perpendicular distances from any inside point to the
   sides add up to 1. So the three pieces always stand exactly as the three perpendiculars from one point ("1 snap = 1
   dot", "pieces = distances to the 3 sides"), and the uniform break points give a uniform point in the triangle.
3. Triangle iff the point is in the middle (medial) triangle; each corner triangle is where one piece is over half.
   The four triangles are congruent (the corners fold onto the middle exactly), so the probability is exactly 1/4.
4. The seeded run on screen: 5 opening trials (3 triangles) plus 9,995 seeded snaps (seed 805) = 10,000 snaps,
   2,504 triangles ("this run: 2,504 of 10,000"), consistent with 1/4.

## Computed checks

Method A: exact geometry (areas of the medial and corner triangles with fractions; the triangle-inequality region in
the unit square integrated exactly). Method B (independent): exhaustive grid over the unit square of break points
and a seeded Monte Carlo, plus the model used on screen (build/studio/stick_model.py).

```python
from fractions import Fraction as F
# Method A1: in the unit square (u, v), u < v: pieces u, v - u, 1 - v all < 1/2  <=>  u < 1/2, v > 1/2, v - u < 1/2.
# That is the triangle with corners (0, 1/2), (1/2, 1/2), (1/2, 1): area 1/8, out of the half-square area 1/2.
area_ok = F(1, 2) * F(1, 2) * F(1, 2)
assert area_ok / F(1, 2) == F(1, 4)
# Method A2: medial triangle of any triangle has 1/4 of its area (side ratio 1/2), and the 3 corners are congruent to it
assert F(1, 2) ** 2 == F(1, 4) and 1 - 3 * F(1, 4) == F(1, 4)
# triangle inequality <=> max piece < 1/2 when pieces sum to 1
for a in [F(i, 40) for i in range(1, 40)]:
    for b in [F(j, 40) for j in range(1, 40)]:
        c = 1 - a - b
        if c <= 0:
            continue
        assert (a < b + c and b < a + c and c < a + b) == (max(a, b, c) < F(1, 2))
# Method B1: exact grid count over break points (midpoints of an N x N grid)
N = 1000
hit = 0
for i in range(N):
    u = (i + .5) / N
    for j in range(N):
        v = (j + .5) / N
        lo, hi = min(u, v), max(u, v)
        if max(lo, hi - lo, 1 - hi) < .5:
            hit += 1
assert abs(hit / N / N - .25) < 1e-3, hit
# Method B2: Monte Carlo
import random
random.seed(1)
n, k = 400000, 0
for _ in range(n):
    u, v = random.random(), random.random()
    lo, hi = min(u, v), max(u, v)
    k += max(lo, hi - lo, 1 - hi) < .5
assert abs(k / n - .25) < .004, k / n
print("probability checks OK", hit / N / N, k / n)
```

```python
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path("build/studio").resolve()))
import numpy as np
import stick_model as SM
# Viviani on the model: distances from P to the three sides equal the pieces, for many snaps
a, b, c, ok, P = SM.snaps()
for i in range(200):
    Pi, feet = SM.feet(a[i], b[i], c[i])
    d = [float(np.linalg.norm(Pi - f)) for f in feet]
    assert max(abs(d[0] - a[i]), abs(d[1] - b[i]), abs(d[2] - c[i])) < 1e-12
    assert abs(sum(d) - 1) < 1e-12
# the on-screen run: 9,995 flood snaps + 5 opening trials (3 triangles) = 10,000 snaps, 2,504 triangles
assert len(ok) == 9995 and SM.TRIAL_OK == [True, True, False, False, True]
assert int(ok.sum()) + 3 == 2504
# triangle snaps are exactly the points in the middle region; corner = one piece over half
r = SM.region(P)
assert np.array_equal(r == 0, ok)
assert np.all(np.maximum(np.maximum(a, b), c)[r > 0] >= .5)
# folding: each corner triangle reflected across its half-height line lands exactly on the middle triangle
mid = {tuple(np.round(x, 12)) for x in SM.__dict__.get("MID", [(SM.VA + SM.VB) / 2, (SM.VB + SM.VC) / 2, (SM.VC + SM.VA) / 2])}
V = [SM.VA, SM.VB, SM.VC]
for cn in range(3):
    m1, m2 = (V[(cn + 1) % 3] + V[cn]) / 2, (V[(cn + 2) % 3] + V[cn]) / 2
    imgs = {tuple(np.round(SM.fold_point(p, cn), 12)) for p in (V[cn], m1, m2)}
    assert imgs == mid, (cn, imgs, mid)
    fp = SM.fold_points(np.array([V[cn], m1, m2]), cn, 1.0)
    assert {tuple(np.round(x, 9)) for x in fp} == {tuple(np.round(x, 9)) for x in mid}
print("model checks OK", int(ok.sum()) + 3)
```

## Sources
- Cut the Knot, "Stick Broken Into Three Pieces" (A. Bogomolny): https://www.cut-the-knot.org/Curriculum/Probability/TriProbability.shtml
  ("the probability that a triangle can be put together from the three pieces is 1/4"; the proof places a point P in
  an equilateral triangle, uses Viviani's theorem, and the favourable region is the medial triangle, one of four
  equal parts). Checked 27 Dec 2026.
- Wolfram MathWorld, "Viviani's Theorem": https://mathworld.wolfram.com/VivianisTheorem.html ("the sum of the
  perpendiculars p_i from P to the sides of the triangle is equal to the altitude h"). Checked 27 Dec 2026.
- MIT OpenCourseWare 6.041SC, "Probability that 3 Pieces Form a Triangle" (recitation problem, answer 1/4):
  https://ocw.mit.edu/courses/6-041sc-probabilistic-systems-analysis-and-applied-probability-fall-2013/
