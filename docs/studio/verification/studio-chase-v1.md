# Verification: studio-chase-v1 (four skaters chase each other on a square rink)

Claims on screen and in the narration:
1. Four skaters start at the corners of a 10 m square and each skates at the same constant speed straight at the
   next one (anticlockwise). They always form a square, which shrinks and turns ("gap" lines drawn between them).
2. Each skater moves at right angles to her chaser's line (right-angle marks at every skater), so her motion never
   changes her chaser's gap: every gap closes at the full skating speed. HUD on every frame:
   "skated s m + gap (10 - s) m = 10.00 m" with a split bar.
3. They circle the centre forever (infinitely many turns), yet each skates exactly 10 m before they meet at the
   centre. The x100 loupe after the meet draws the last 0.3 m of the four trails magnified 100 times: still turning.
4. Unrolling each trail while keeping its length (curvature scaled down to zero, arc length fixed) lays it exactly
   along the side from its own corner to the next corner: the four trails rebuild the square, each exactly 10 m.
5. The finale replays the chase from the corners (same model, 1.6 x speed).

Model: build/studio/chase_model.py. The film reads every position from it; qc.json display checks compare the HUD
(skated, gap) with the model, the drawn gap with 10 - skated, and check that each fully unrolled trail ends on the next
corner.

## Computed checks

Method 1: exact analysis (sympy) of the closed form: in the square formation the inward radial speed is
v sin 45 degrees, so r = (S - s)/sqrt 2 and the angle is angle0 + ln(r0/r); the closed-form positions satisfy the
pursuit equation (velocity = unit vector to the next skater, speed 1) identically; the gap is S - s; the angle diverges.
Method 2: independent numerical integration of the pursuit equations (four points, each stepping toward the next,
no formula used), measuring distance travelled until they meet, the gap over time, the right angle, and the winding;
plus the general n-gon formula S / (1 - cos(2 pi / n)) checked by simulation for n = 3 and 6.

```python
import math, sys
import numpy as np
import sympy as sp

S = 10
# Method 1: closed form satisfies the pursuit ODE exactly
s = sp.symbols("s", nonnegative=True)
r0 = sp.Integer(S) / sp.sqrt(2)
def P(k):
    r = (S - s) / sp.sqrt(2)
    a = sp.pi * (sp.Rational(5, 4) + sp.Rational(k, 2)) + sp.log(r0 / r)
    return sp.Matrix([r * sp.cos(a), r * sp.sin(a)])
p0, p1, p3 = P(0), P(1), P(3)
d = p1 - p0
Z = lambda e: sp.simplify(sp.trigsimp(sp.expand(e)))
assert Z(d.dot(d) - (S - s) ** 2) == 0                               # gap = S - skated
vel = sp.diff(p0, s)
assert Z(vel.dot(vel) - 1) == 0                             # unit speed (s is arc length)
assert [sp.simplify(x) for x in vel * (S - s) - d] == [0, 0]               # heads straight at the next skater
inc = p0 - p3                                                         # chaser 3's line into skater 0
assert Z(vel.dot(inc)) == 0                                 # moves at right angles to her chaser's line
ang = sp.log(r0 / ((S - s) / sp.sqrt(2)))
assert sp.limit(ang, s, S, "-") == sp.oo                              # infinitely many turns

# Method 2: numerical pursuit, no closed form
def chase(n, side=10.0, ds=1e-4):
    R = side / (2 * math.sin(math.pi / n))
    Pn = np.array([[R * math.cos(2 * math.pi * k / n), R * math.sin(2 * math.pi * k / n)] for k in range(n)])
    walked, wind, prev = 0.0, 0.0, math.atan2(Pn[0, 1], Pn[0, 0])
    gaps = []
    while True:
        dv = np.roll(Pn, -1, 0) - Pn
        g = np.linalg.norm(dv, axis=1)
        if g[0] < 1e-3:
            break
        gaps.append((walked, g[0]))
        step = min(ds, g[0] / 200)
        Pn = Pn + dv / g[:, None] * step
        walked += step
        a = math.atan2(Pn[0, 1], Pn[0, 0])
        wind += (a - prev + math.pi) % (2 * math.pi) - math.pi
        prev = a
    return walked + g[0] / (1 - math.cos(2 * math.pi / n)), np.array(gaps), wind

L4, gaps4, wind4 = chase(4)
assert abs(L4 - 10.0) < 1e-3, L4
assert np.abs(gaps4[:, 0] + gaps4[:, 1] - 10.0).max() < 1e-3          # skated + gap = 10 throughout
assert wind4 > 0                                                       # anticlockwise winding
# winding keeps growing as the gap shrinks: one turn per factor e^(2 pi) ~ 535 in gap
assert abs(wind4 - math.log(10 / 1e-3)) < 0.05, wind4
L3, _, _ = chase(3)
L6, _, _ = chase(6)
assert abs(L3 - 20 / 3) < 2e-3 and abs(L6 - 20.0) < 5e-3, (L3, L6)

# The film's own model agrees with both
import pathlib
sys.path.insert(0, str(pathlib.Path("build/studio").resolve()))
import chase_model as CM
for sk in (0.0, 2.5, 5.0, 7.5, 9.0, 9.9):
    pts = [CM.pos(k, sk) for k in range(4)]
    assert abs(math.dist(pts[0], pts[1]) - (10 - sk)) < 1e-9
e = CM.uncurl(0, 1.0)
assert math.dist(e[-1], CM.pos(1, 0.0)) < 1e-3                        # unrolled trail ends on the next corner
seg = np.linalg.norm(np.diff(CM.uncurl(0, 0.5), axis=0), axis=1).sum()
assert abs(seg - 10.0) < 1e-3                                          # length kept while it unrolls
print("square", round(L4, 4), "triangle", round(L3, 4), "hexagon", round(L6, 4), "winding to 1 mm", round(wind4, 3))
```

## Sources

- Wolfram MathWorld, "Mice Problem": n mice at the vertices of a regular n-gon each run toward the next; "The mice each
  trace out a logarithmic spiral", meet in the centre and "travel a distance d_n = 1/(1 - cos(2 pi/n))" (unit side; 1
  for the square). https://mathworld.wolfram.com/MiceProblem.html
- Cut the Knot, "Four Turtles (or Bugs, or Dogs, etc.)": "the direction of the motion of turtle B is perpendicular to
  the directions of the motion of turtle A", so the distance covered is the side S; general D = S/(1 - cos 2 alpha).
  https://www.cut-the-knot.org/Curriculum/Geometry/FourTurtles.shtml
- Wikipedia, "Mice problem": each mouse traces a logarithmic spiral; the curves meet in the centre.
  https://en.wikipedia.org/wiki/Mice_problem
- Infinitely many turns: a logarithmic spiral's angle grows as ln(r0/r), which has no bound as r -> 0 (computed above,
  Method 1 limit and Method 2 winding = ln(10 m / 1 mm) radians at a 1 mm gap).
