# Verification record: studio-wheels-v1 (The Square Wheel)

Claims on screen and in the narration:
1. "Can a square wheel roll smoothly? On this road, yes. The axle never rises or falls." / HUD "AXLE HEIGHT:
   CONSTANT", "the lamp draws a level line": a square of inradius r (side 2r) rolling without slipping on the road
   y = -r cosh(x / r), |x - kP| <= r asinh(1) (arches repeated with period P = 2 r asinh(1)), keeps its centre at
   height 0 at all times. The contact point is straight below the axle. (The tea on the fork stays level because the
   axle moves at constant height and, in the film, at constant speed: no vertical acceleration.)
2. "Each bump is a hanging chain curve, exactly one side long." / HUD "arch length 2.000 = side 2.000", bench label
   "unrolled arch = 2.000 = one side" (r = 1): each arch is an inverted catenary (the catenary y = cosh x is the curve
   of a hanging chain) and its arc length is 2 sinh(asinh 1) = 2 = the side of the square.
3. "Five sides, six, or eight: every shape has its own road." / HUD "4 sides or more; triangles crash": for every
   regular n-gon of inradius 1 the road y = -cosh(x), |x| <= asinh(tan(pi / n)), works the same way (arc length of one
   arch = side 2 tan(pi / n)); for n = 3 the triangle cuts into the neighbouring arch (Hall and Wagon 1992), for
   n >= 4 it never does.
4. "More sides, flatter bumps." / HUD "SIDES: n", "bump height: x% of radius": bump height (arch top to arch end)
   = sec(pi / n) - 1 radii: n = 8: 8.2%, 16: 2.0%, 32: 0.48%, 64: 0.12%.
5. "A circle needs a road that is perfectly flat." / HUD "A CIRCLE", "bump height 0: a flat road": sec(pi / n) - 1
   tends to 0 as n grows; a circle rolls with its centre at constant height on a straight line.
The film's own model (build/studio/wheels_v1.py) asserts claims 1-3 at import and display() checks on every rendered
frame that each drawn wheel touches its road and never goes through it (qc.json numeric_mismatches).

## Computed checks

Method 1: exact symbolic algebra (sympy): the axle position for a polygon side tangent to y = -cosh x at x = u, with
no slip, is (u, 0); arc length of an arch equals the side.

```python
import sympy as sp
u = sp.symbols('u', real=True)
n = sp.symbols('n', positive=True)
P = sp.Matrix([u, -sp.cosh(u)])
Tg = sp.Matrix([1, -sp.sinh(u)]) / sp.cosh(u)          # unit tangent of the road (|(1, -sinh u)| = cosh u)
N = sp.Matrix([sp.sinh(u), 1]) / sp.cosh(u)            # unit normal, pointing up
s_ = sp.sinh(u)                                         # arc length from the arch top = distance rolled along the side
A = P - s_ * Tg + N                                     # side midpoint is s_ back along the side; axle 1 above it
assert sp.simplify(A[0] - u) == 0
assert sp.simplify(A[1].rewrite(sp.exp)) == 0
L = sp.asinh(sp.tan(sp.pi / n))
arc = sp.integrate(sp.cosh(u), (u, -L, L))              # sqrt(1 + sinh^2) = cosh
assert sp.simplify(arc - 2 * sp.tan(sp.pi / n)) == 0
assert sp.simplify(arc.subs(n, 4) - 2) == 0             # square: arch 2 = side 2
for k, v in {8: 0.0824, 16: 0.0196, 32: 0.0048, 64: 0.0012}.items():
    b = float(1 / sp.cos(sp.pi / k) - 1)
    assert abs(b - v) < 5e-5, (k, b)
assert sp.limit(1 / sp.cos(sp.pi / n) - 1, n, sp.oo) == 0
print("method 1 ok")
```

Method 2: brute-force geometry with no calculus: place the rigid polygon (sampled densely) at each axle position
along the road with the rotation theta = -atan(sinh x), and measure the gap between the polygon and the road; the
gap must be 0 at the contact (touching) and never negative (no penetration). Arc lengths are summed from 200,000
chords. Also confirms the triangle penetrates and the zone percentages shown on screen.

```python
import math
import numpy as np

def run(n, steps=301):
    L = math.asinh(math.tan(math.pi / n)); P = 2 * L
    R = 1 / math.cos(math.pi / n)
    V = [(R * math.cos(-math.pi / 2 + math.pi / n + 2 * math.pi * k / n), R * math.sin(-math.pi / 2 + math.pi / n + 2 * math.pi * k / n)) for k in range(n)]
    pts = np.array([np.array(V[k]) + (np.array(V[(k + 1) % n]) - np.array(V[k])) * s for k in range(n) for s in np.linspace(0, 1, 300, endpoint=False)])
    road = lambda x: -np.cosh(((x + L) % P) - L)
    lo, hi = 1e9, -1e9
    for x in np.linspace(-L, L, steps):
        th = -math.atan(math.sinh(x))
        c, s = math.cos(th), math.sin(th)
        q = pts @ np.array([[c, s], [-s, c]]) + np.array([x, 0.0])
        g = (q[:, 1] - road(q[:, 0])).min()
        lo, hi = min(lo, g), max(hi, g)
    xs = np.linspace(-L, L, 200001)
    arc = np.hypot(np.diff(xs), np.diff(-np.cosh(xs))).sum()
    return lo, hi, arc, 2 * math.tan(math.pi / n)

for n in (4, 5, 6, 8, 16, 32, 64):
    lo, hi, arc, side = run(n)
    assert lo > -1e-9 and hi < 2e-4, (n, lo, hi)          # touches, never penetrates; the axle height 0 is consistent
    assert abs(arc - side) < 1e-8, (n, arc, side)
lo, hi, arc, side = run(3)
assert lo < -0.09                                         # the triangle cuts about 0.095 radii into the road
shown = {8: "8.2%", 16: "2.0%", 32: "0.48%", 64: "0.12%"}
for k, txt in shown.items():
    b = 100 * (1 / math.cos(math.pi / k) - 1)
    assert (f"{b:.1f}%" if b >= 1 else f"{b:.2f}%") == txt
print("method 2 ok")
```

## Sources

- Leon Hall and Stan Wagon, "Roads and Wheels", Mathematics Magazine 65 (1992), 283-301: the road for a regular
  n-gon wheel is a sequence of inverted catenary arcs; the triangle fails because it hits the road.
  https://scholarsmine.mst.edu/math_stat_facwork/459
- Wolfram Demonstrations Project, "Roads and Wheels" (Stan Wagon): https://demonstrations.wolfram.com/RoadsAndWheels/
- Harvey Mudd College Math Fun Facts, "Bike with Square Wheels": https://math.hmc.edu/funfacts/?p=172
- Science News (Ivars Peterson), "Riding square wheels": https://www.sciencenews.org/article/riding-square-wheels
  (the square-wheeled tricycle built at Macalester College).
