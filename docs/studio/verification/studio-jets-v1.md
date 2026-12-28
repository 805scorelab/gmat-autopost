# Verification: studio-jets-v1 (Which Jet Lands Farthest?)

Pillar E, mathematics of the physical world. Setting: a tank standing on the floor, water held at a steady level
(a tap refills it), five small holes in the side wall at 1/6, 2/6, 3/6, 4/6 and 5/6 of the water depth (numbered 1 to 5
from the bottom). Ideal jets: no air drag, Torricelli efflux speed, jets land on the floor the tank stands on. These
assumptions are stated on screen and in the caption.

Claims on screen and in the narration (water depth = 1):

1. The bottom jet leaves fastest (speed sqrt(2 g (depth above the hole)) is largest for the lowest hole) but it hits
   the floor first (fall time sqrt(2 y / g) is smallest for the lowest hole).
2. Reach of the hole at height y: x = 2 sqrt(y (1 - y)) water depths. Shown values: hole 1: 0.75, hole 2: 0.94,
   hole 3: 1.00, hole 4: 0.94, hole 5: 0.75 (two decimals; exact values sqrt(5)/3, 2 sqrt(2)/3, 1).
3. The middle jet (hole 3) lands farthest, 0.06 water depths beyond jets 2 and 4 (1 - 2 sqrt(2)/3 = 0.057); the top and bottom jets (5 and 1) land on the same spot (so do 2 and 4).
4. Half of each reach, laid horizontally from the wall at its hole's height, ends on a semicircle whose diameter is
   the water column: (x/2)^2 + (y - 1/2)^2 = (1/2)^2 for every hole height.
5. So the best jet (the middle hole) lands exactly one water depth from the tank: the largest half reach is the
   radius, 1/2, and the full reach is 1. True for any depth (the reach scales with the depth and does not depend on g).
6. The slow-motion flight on screen keeps the true proportions: horizontal position grows linearly in time and the
   jet's flight time is proportional to sqrt(y).

## Computed checks

Method A: exact algebra with fractions (x^2 = 4 y (1 - y) is rational for every hole) and the closed-form argmax.
Method B (independent): numerical integration of a falling water parcel launched horizontally at the Torricelli speed
for a real tank (depth 1.2 m, g = 9.81 m/s^2), a dense search for the best hole height, and the screen model
build/studio/jets_model.py.

```python
from fractions import Fraction as F
import math

holes = [F(i, 6) for i in range(1, 6)]
sq = [4 * y * (1 - y) for y in holes]                      # reach squared, exact
assert sq == [F(5, 9), F(8, 9), F(1), F(8, 9), F(5, 9)]
reach = [math.sqrt(v) for v in sq]
assert [f"{r:.2f}" for r in reach] == ["0.75", "0.94", "1.00", "0.94", "0.75"]
assert abs(reach[0] - math.sqrt(5) / 3) < 1e-15 and abs(reach[1] - 2 * math.sqrt(2) / 3) < 1e-15
# same spot: y and 1 - y give the same reach exactly
assert sq[0] == sq[4] and sq[1] == sq[3]
# middle wins: 4y(1-y) = 1 - (2y - 1)^2 <= 1 with equality only at y = 1/2
for y in holes:
    assert 4 * y * (1 - y) == 1 - (2 * y - 1) ** 2
assert max(sq) == 1 and sq.index(max(sq)) == 2
assert f"{1 - reach[1]:.2f}" == "0.06"                     # margin of the middle jet over jets 2 and 4, shown "+0.06"
# half reach on the semicircle with the column as diameter: (x/2)^2 + (y - 1/2)^2 = 1/4, exactly
for y, s in zip(holes, sq):
    assert s / 4 + (y - F(1, 2)) ** 2 == F(1, 4)
# bottom fastest, bottom lands first (speed^2 ~ 1 - y, time^2 ~ y)
speeds2 = [2 * (1 - y) for y in holes]
times2 = [2 * y for y in holes]
assert speeds2 == sorted(speeds2, reverse=True) and times2 == sorted(times2)
print("exact checks OK", [round(r, 4) for r in reach])
```

```python
import math

# Method B: simulate a real tank, depth 1.2 m, g = 9.81; parcel leaves horizontally at sqrt(2 g h_above)
g, D = 9.81, 1.2
def simulate(yh, dt=1e-5):
    vx = math.sqrt(2 * g * (D - yh))
    x, y, vy, t = 0.0, yh, 0.0, 0.0
    while y > 0:
        # semi-implicit Euler
        vy -= g * dt
        y += vy * dt
        x += vx * dt
        t += dt
    return x, t, vx

res = [simulate(D * i / 6) for i in range(1, 6)]
reach = [r[0] / D for r in res]                              # in water depths
assert [f"{r:.2f}" for r in reach] == ["0.75", "0.94", "1.00", "0.94", "0.75"], reach
assert abs(reach[0] - reach[4]) < 1e-3 and abs(reach[1] - reach[3]) < 1e-3
assert max(range(5), key=lambda i: reach[i]) == 2
assert res[0][2] == max(r[2] for r in res) and res[0][1] == min(r[1] for r in res)   # fastest, lands first
# dense search: the best hole height is half the depth and its reach is the depth
best = max((simulate(D * k / 200, 2e-5)[0], k) for k in range(1, 200))
assert best[1] == 100 and abs(best[0] / D - 1) < 1e-3, best
# semicircle: every half reach endpoint is at distance 1/2 from the column's midpoint
for i, r in enumerate(reach):
    y = (i + 1) / 6
    assert abs(math.hypot(r / 2, y - .5) - .5) < 1e-3
print("simulation OK", [round(r, 4) for r in reach], best)
```

```python
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path("build/studio").resolve()))
import jets_model as J
# the screen model: reach, labels, landing point and the semicircle used on screen
assert [J.label(J.reach(y)) for y in J.HOLES] == ["0.75", "0.94", "1.00", "0.94", "0.75"]
for y in J.HOLES:
    x, yy = J.point(y, 1.0)
    assert abs(yy) < 1e-12 and abs(x - J.reach(y)) < 1e-12
    x0, y0 = J.point(y, 0.0)
    assert x0 == 0 and abs(y0 - y) < 1e-12
    # the drawn path is the true parabola: y = y0 - (g / 2) (x / v)^2 with g = 1
    for u in (0.25, 0.5, 0.75):
        x, yy = J.point(y, u)
        assert abs(yy - (y - 0.5 * (x / J.speed(y)) ** 2)) < 1e-12
    assert abs((J.reach(y) / 2) ** 2 + (y - .5) ** 2 - .25) < 1e-12
assert abs(J.reach(.5) - 1) < 1e-15
# the sweep of a hole along the wall: reach rises to 1 at mid height, then falls; symmetric
ys = [k / 1000 for k in range(1001)]
r = [J.reach(y) for y in ys]
assert max(r) == r[500] == 1.0 and all(abs(r[k] - r[1000 - k]) < 1e-12 for k in range(1001))
print("screen model OK")
```

## Sources

- Purdue University Physics Lecture Demonstrations, 2B-07 (Torricelli's tank): "It is observed that the maximum range
  occurs in the stream that exits at the center"; two hole positions (h and H - h) give the same range.
  https://www.physics.purdue.edu/demos/display_page.php?item=2B-07
- Torricelli's law (efflux speed sqrt(2 g h) for a small opening at depth h below the surface).
  https://en.wikipedia.org/wiki/Torricelli%27s_law
- LibreTexts, General Physics I, 52.04 Torricelli's Theorem (derivation from Bernoulli's equation).
  https://phys.libretexts.org/Courses/Prince_Georges_Community_College/General_Physics_I%3A_Classical_Mechanics/52%3A_Fluid_Dynamics/52.04%3A_Torricellis_Theorem
- Geometric mean (altitude) theorem: in a semicircle on a diameter split into y and 1 - y, the half chord at that point
  is sqrt(y (1 - y)); here it is half the reach. https://en.wikipedia.org/wiki/Geometric_mean_theorem
- Real jets lose a few percent of their speed (discharge and velocity coefficients) and feel drag; a uniform loss scales
  every reach by the same factor, so the order of the jets and the middle-hole maximum stay, which is why the film says
  "ideal jets".
