# Verification: studio-arch-v1 (The Light on the Tire)

Pillar B, geometry in motion. Claims on screen and in the narration (wheel radius r, a light on the outer edge of the
tire, the wheel rolls one full turn without slipping on a flat road):

1. In one turn the bike (the axle, and the tire print on the road) moves one circumference, 2 pi r = pi diameters,
   shown as "3.14 diameters" (pi rounded to two decimals).
2. The light traces one arch of a cycloid, x = r(t - sin t), y = r(1 - cos t). Its length is exactly 8r = 4 diameters.
3. So the light travels 8r / (2 pi r) = 4 / pi = 1.273 times as far: 27% farther (rounded down from 27.3%).
4. The straightening animation keeps the path's length 8r at every frame (every tangent angle is scaled by 1 - k).
5. The area under one arch is exactly 3 pi r^2 = 3 wheels. Shown as: the wheel itself at mid-roll fits under the top of
   the arch (circle centred at (pi r, r), touching the road and the arch top), and each of the two side regions between
   road, arch and that wheel has area pi r^2, exactly one more wheel. The pour animation conserves area every frame.

## Computed checks

Method A: closed forms (arc length integral and area integral in exact symbolic form with fractions of pi). Method B
(independent): numerical polyline length of the sampled curve, a grid / Monte Carlo area of the region and of each side
region, and the morph length from build/studio/cycloid_model.py.

```python
import math, random

# Method A: closed forms. |P'(t)| = r * sqrt((1-cos t)^2 + sin^2 t) = 2 r sin(t/2); integral over [0, 2 pi] = 8 r
r = 1.0
L_closed = 4 * r * (1 - math.cos(math.pi))            # 4r(1 - cos(t/2)) at t = 2 pi
assert L_closed == 8
# area: integral of y dx = integral r(1 - cos t) * r(1 - cos t) dt = r^2 * (2 pi * 3/2) = 3 pi r^2
A_closed = r * r * (2 * math.pi * 1.5)
assert abs(A_closed - 3 * math.pi) < 1e-12
assert abs(8 / (2 * math.pi) - 4 / math.pi) < 1e-15
ratio = 4 / math.pi
assert 1.27 < ratio < 1.274 and int((ratio - 1) * 100) == 27       # "27% farther"
assert round(math.pi, 2) == 3.14                                  # bike: 3.14 diameters

# Method B1: polyline length of the sampled arch
N = 200000
pts = [(t - math.sin(t), 1 - math.cos(t)) for t in (2 * math.pi * i / N for i in range(N + 1))]
L_num = sum(math.dist(pts[i], pts[i + 1]) for i in range(N))
assert abs(L_num - 8) < 1e-6, L_num

# Method B2: area under the arch by the trapezoid rule on y dx, and Monte Carlo of the side region
A_num = sum((pts[i + 1][0] - pts[i][0]) * (pts[i + 1][1] + pts[i][1]) / 2 for i in range(N))
assert abs(A_num - 3 * math.pi) < 1e-6

def h(x):                                   # arch height at abscissa x (bisection on t - sin t = x)
    lo, hi = 0.0, 2 * math.pi
    for _ in range(60):
        m = (lo + hi) / 2
        if m - math.sin(m) < x: lo = m
        else: hi = m
    return 1 - math.cos(lo)

random.seed(805)
n, hit = 400000, 0
for _ in range(n):                          # left side region: x in [0, pi], 0 <= y <= arch, outside the middle wheel
    x, y = random.uniform(0, math.pi), random.uniform(0, 2)
    if y <= h(x) and (x - math.pi) ** 2 + (y - 1) ** 2 >= 1:
        hit += 1
side = hit / n * (2 * math.pi)
assert abs(side - math.pi) < 0.02, side      # one side region = one wheel (pi), MC tolerance
# middle wheel fits: touches road (y = 0) and arch top (pi, 2), and stays under the arch everywhere
for i in range(1, 400):
    x = math.pi - 1 + 2 * i / 400
    top = 1 + math.sqrt(max(0.0, 1 - (x - math.pi) ** 2))
    assert top <= h(x) + 1e-9
print("cycloid checks OK", L_num, A_num, side)
```

```python
import sys, pathlib
sys.path.insert(0, str(pathlib.Path("build/studio").resolve()))
import cycloid_model as C, math
# the morph used on screen keeps the length 8 at every frame and ends on a straight segment of length 8
for k in [i / 20 for i in range(21)]:
    x, y = C.morph_curve(k, 4000)
    assert abs(C.polyline_length(x, y) - 8) < 1e-9
x, y = C.morph_curve(1.0, 4000)
assert abs(x[-1] - 8) < 1e-9 and abs(max(y) - min(y)) < 1e-12
# the pour table used on screen: one side region totals exactly pi and its fill level is monotone
assert abs(C.lobe_area_below(2.0) - math.pi) < 1e-12
lv = [C.level_for_area(a * math.pi / 10) for a in range(11)]
assert all(b >= a for a, b in zip(lv, lv[1:]))
print("model checks OK")
```

## Sources
- MacTutor History of Mathematics, "Cycloid" (University of St Andrews):
  https://mathshistory.st-andrews.ac.uk/Curves/Cycloid/ ("the length of the arch being 8a" (Wren); "the area under an
  arch is 3 pi a^2" (Roberval); parametric equation x = at - h sin t, y = a - h cos t with h = a).
- Wolfram Demonstrations, "Cumulative Area under a Cycloid versus the Area of Its Rolling Circle":
  https://demonstrations.wolfram.com/CumulativeAreaUnderACycloidVersusTheAreaOfItsRollingCircle/
- The film's own model: build/studio/cycloid_model.py.
