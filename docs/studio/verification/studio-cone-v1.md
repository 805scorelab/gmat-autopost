# Verification: studio-cone-v1 (fill a cone glass to half its height: one eighth full)

Claims on screen and in the narration:
1. A cone-shaped glass (the bowl is a right circular cone, apex down) filled to half its height holds one eighth of
   what it holds when full (12.5%), not half.
2. Eight equal shots fill the glass. The liquid in the half-height glass fills exactly one of the eight shot glasses.
3. Pouring the shots back one at a time, the level after n shots is (n / 8)^(1/3) of the height:
   50.0%, 63.0%, 72.1%, 79.4%, 85.5%, 90.9%, 95.6%, 100%. Seven more shots fill the top half.
4. Half full (4 shots) is at 79.4% of the height (2^(-1/3) = 0.7937), shown as "half full: 79% of the height".
5. Why: the half-height liquid is the whole bowl shrunk by one half in width, depth and height. Stretching it to
   twice the width doubles its volume (2 shots); twice the depth, 4 shots; twice the height, 8 shots = the full glass.
   1/2 x 1/2 x 1/2 = 1/8.
Assumptions stated on screen: an ideal cone (the bowl's inside is a straight-sided cone with its point at the bottom);
the stem is solid.

Model: build/studio/cone_model.py. The film reads every level, percentage and shot count from it; qc.json display
checks compare the HUD (shots, height %, fullness %) with the model on every frame.

## Computed checks

Method 1: exact algebra (sympy): the volume of a cone of height h with radius proportional to h, integration of the
disc areas, and the determinant of the stretch maps.
Method 2: an independent Monte Carlo fill (random points in the bounding box of the bowl, counted inside the cone and
below a level), plus a numerical voxel count of the stretched cones.

```python
import math, random, sys, pathlib
import sympy as sp
sys.path.insert(0, str(pathlib.Path("build/studio").resolve()))
import cone_model as CM

# Method 1: algebra
h, H, R, y = sp.symbols("h H R y", positive=True)
V = sp.integrate(sp.pi * (R * y / H) ** 2, (y, 0, h))          # stack of discs, radius grows linearly from the apex
Vfull = V.subs(h, H)
assert sp.simplify(Vfull - sp.pi * R ** 2 * H / 3) == 0
assert sp.simplify(V.subs(h, H / 2) / Vfull - sp.Rational(1, 8)) == 0      # half the height: one eighth
n = sp.symbols("n", positive=True)
lev = (n / 8) ** sp.Rational(1, 3) * H
assert sp.simplify(V.subs(h, lev) / Vfull - n / 8) == 0                    # level after n shots holds n/8
assert sp.nsimplify(sp.Rational(1, 2) ** sp.Rational(1, 3)).evalf(8) - sp.Float(0.79370053, 8) < 1e-7
pcts = [round(100 * (k / 8) ** (1 / 3), 1) for k in range(1, 9)]
assert pcts == [50.0, 63.0, 72.1, 79.4, 85.5, 90.9, 95.6, 100.0], pcts
assert [round(100 * x, 1) for x in CM.LEVELS[1:]] == pcts
assert f"{100 * CM.HALF_FULL_H:.0f}" == "79" and abs(CM.pct_full(0.5) - 12.5) < 1e-12
# stretch maps: diag(2,1,1), diag(2,2,1), diag(2,2,2) have determinants 2, 4, 8
for d, want in (((2, 1, 1), 2), ((2, 2, 1), 4), ((2, 2, 2), 8)):
    assert sp.Matrix.diag(*d).det() == want and CM.stretch_volume(*d) == want

# Method 2a: Monte Carlo fill of the ideal bowl (apex at 0, rim radius R at height 1)
random.seed(805)
Rr, N = CM.RB, 400000
inside = below_half = below_hf = 0
for _ in range(N):
    px, pz, py = random.uniform(-Rr, Rr), random.uniform(-Rr, Rr), random.uniform(0, 1)
    if math.hypot(px, pz) <= Rr * py:
        inside += 1
        below_half += py <= 0.5
        below_hf += py <= CM.HALF_FULL_H
assert abs(below_half / inside - 0.125) < 0.003, below_half / inside
assert abs(below_hf / inside - 0.5) < 0.005, below_hf / inside
assert abs(inside / N * (2 * Rr) ** 2 - CM.V_FULL) < 0.004

# Method 2b: voxel count of the half-height cone and its stretched copies
def vox(ax, az, ay, m=90):
    """volume of the cone of height ay/2 and elliptical rim (ax, az) x radius R/2, by voxels"""
    hh, rr = 0.5 * ay, 0.5 * Rr
    cnt = 0
    for i in range(m):
        yy = (i + .5) / m * hh
        sc = rr * yy / hh
        for j in range(m):
            for k in range(m):
                xx, zz = (j + .5) / m * 2 - 1, (k + .5) / m * 2 - 1
                if xx * xx + zz * zz <= (sc / rr) ** 2:
                    cnt += 1
    return cnt / m ** 3 * (2 * rr * ax) * (2 * rr * az) * hh
base = vox(1, 1, 1)
for d, want in (((2, 1, 1), 2), ((2, 2, 1), 4), ((2, 2, 2), 8)):
    assert abs(vox(*d) / base - want) < 1e-9
assert abs(vox(2, 2, 2) - CM.V_FULL) / CM.V_FULL < 0.02
print("cone checks PASS", pcts)
```

## Sources
- Volume of a cone, V = (1/3) pi r^2 h, and similar solids scaling volume by the cube of the linear scale: standard
  solid geometry (e.g. OpenStax, *Calculus Volume 1*, section 6.2 "Determining Volumes by Slicing", which derives the
  cone's volume by integrating disc areas; https://openstax.org/books/calculus-volume-1/pages/6-2-determining-volumes-by-slicing).
- A linear map scales volumes by the absolute value of its determinant: OpenStax, *Calculus Volume 3*, section 5.7
  "Change of Variables in Multiple Integrals" (Jacobian); https://openstax.org/books/calculus-volume-3/pages/5-7-change-of-variables-in-multiple-integrals.
- All percentages are computed in the code above and in build/studio/cone_model.py; no external statistic is used.
