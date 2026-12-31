# Verification: studio-ladder-v1 (the sliding ladder and the wheel that draws straight lines)

Claims on screen and in the narration:
1. A 4 m ladder slides down a wall (top on the wall, foot on the floor). Its middle draws an exact quarter circle about
   the wall-floor corner, radius 2 m: "middle to corner: always 2.00 m". The live top and foot heights shown in act 1
   are L sin(theta) and L cos(theta).
2. Why: the mirror ladder from the corner O to C = (foot x, top y) is the other diagonal of the rectangle O, top, C,
   foot; the diagonals of a rectangle are equal (4 m) and bisect each other, so both ladders share the middle and the
   middle is 4 m / 2 = 2 m from the corner.
3. Letting the ladder slide on through the corner (ends on two crossed rails), the ladder is the diameter of a wheel
   4 m across rolling inside a ring 8 m across (radius 2 m inside radius 4 m; Tusi couple). The wheel's hub (the
   ladder's middle) circles the centre at 2 m.
4. Every point on that wheel's rim moves in a straight line through the centre: 8 lanterns 45 degrees apart on the rim
   ride 8 straight lines 22.5 degrees apart.

Model: build/studio/tusi_model.py. The film reads every position from it; qc.json display checks compare the HUD
(top, foot, middle-to-corner distance) with the model and check that each lantern drawn lies on its line.

## Computed checks

Method 1: exact algebra (sympy): |OM| = L/2 identically; the rim-point formula equals a multiple of a fixed unit
vector; the ladder ends are rim points 180 and 0.
Method 2: independent numerical simulation of rolling without slipping (the wheel's spin is integrated from the
no-slip condition, not taken from the formula), then a least-squares line fit of each tracked rim point's path, plus
random ladder positions measured directly.

```python
import math, random
import numpy as np
import sympy as sp

# Method 1: algebra
th, al, Ls = sp.symbols("theta alpha L", positive=True)
A = sp.Matrix([0, Ls * sp.sin(th)]); B = sp.Matrix([Ls * sp.cos(th), 0]); M = (A + B) / 2
assert sp.simplify(M.dot(M) - (Ls / 2) ** 2) == 0                       # |OM| = L/2 for every angle
C = sp.Matrix([Ls * sp.cos(th), Ls * sp.sin(th)])                        # mirror ladder top: other diagonal
assert sp.simplify((C / 2 - M).norm()) == 0 and sp.simplify(C.norm() - Ls) == 0
r = Ls / 2
P = M + r * sp.Matrix([sp.cos(al - th), sp.sin(al - th)])
u = sp.Matrix([sp.cos(al / 2), sp.sin(al / 2)])
assert sp.simplify(P - Ls * sp.cos(th - al / 2) * u) == sp.zeros(2, 1)   # rim point = scalar x fixed direction
assert sp.simplify(P.subs(al, sp.pi) - A) == sp.zeros(2, 1)              # top end is rim angle 180
assert sp.simplify(P.subs(al, 0) - B) == sp.zeros(2, 1)                  # foot is rim angle 0

# Method 2a: random ladder positions, measured
L = 4.0
random.seed(805)
for _ in range(10000):
    t = random.uniform(0, math.pi / 2)
    a, b = (0, L * math.sin(t)), (L * math.cos(t), 0)
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    assert abs(math.hypot(*m) - 2.0) < 1e-12
    assert abs(math.dist(a, b) - 4.0) < 1e-12
assert f"{2.0:.2f}" == "2.00"

# Method 2b: simulate a wheel of radius 2 rolling without slipping inside a ring of radius 4
Rr, rw = 4.0, 2.0
n = 200000
phi = np.linspace(0, 4 * math.pi, n)            # hub angle about the centre (two laps)
spin = np.zeros(n)                               # wheel's own rotation, integrated from no-slip
for i in range(1, n):
    dphi = phi[i] - phi[i - 1]
    # hub speed (Rr - rw) dphi must equal -rw dspin at the contact point (contact velocity zero)
    spin[i] = spin[i - 1] - (Rr - rw) / rw * dphi
hub = np.stack([(Rr - rw) * np.cos(phi), (Rr - rw) * np.sin(phi)], 1)
lines = []
for k in range(8):
    a0 = math.radians(45 * k)
    pts = hub + rw * np.stack([np.cos(a0 + spin), np.sin(a0 + spin)], 1)
    c = pts - pts.mean(0)
    _, s, vt = np.linalg.svd(c, full_matrices=False)
    assert s[1] / s[0] < 1e-6, s                    # the path is a straight segment
    ext = c @ vt[0]
    assert abs(ext.max() - 4.0) < 1e-3 and abs(ext.min() + 4.0) < 1e-3   # a full diameter of the ring
    assert np.abs(pts.mean(0)).max() < 1e-3          # through the centre
    lines.append(math.degrees(math.atan2(vt[0][1], vt[0][0])) % 180)
lines = sorted(lines)
gaps = np.diff(lines + [lines[0] + 180])
assert len(set(round(x, 3) for x in lines)) == 8 and np.allclose(gaps, 22.5, atol=1e-3), (lines, gaps)
assert np.allclose(np.hypot(*hub.T), 2.0)        # hub circles at 2 m
print("lines (deg):", [round(x, 2) for x in lines])
```

## Sources

- Wolfram MathWorld, "Tusi Couple": "a 2-cusped hypocycloid obtained by rolling a circle of radius a inside a circle of
  radius 2a. The result is a line segment." https://mathworld.wolfram.com/TusiCouple.html
- Wikipedia, "Tusi couple" (Nasir al-Din al-Tusi, 13th century): every point on the small circle traces a diameter of
  the large circle. https://en.wikipedia.org/wiki/Tusi_couple
- University of Georgia, Mathematics Education Situations, "Situation 08: Ladder": the midpoint of a ladder sliding
  down a wall moves on a circular arc centred at the corner, radius half the ladder (midpoint of the hypotenuse is
  equidistant from the three vertices). https://jwilson.coe.uga.edu/situations/Situation.8/Sit8_Ladder_090907x.pdf
- matematicasvisuales, "Drawing Ellipses: Ellipsograph or Trammel of Archimedes": a rod whose ends slide on two
  perpendicular lines (the same mechanism as the ladder's ends on the crossed rails).
  https://www.matematicasvisuales.com/english/html/geometry/elipses/trammel2.html
