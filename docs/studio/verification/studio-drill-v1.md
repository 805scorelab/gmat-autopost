# Verification: studio-drill-v1 (the roller that drills a square hole)

Claims on screen and in the narration:
1. The rollers are Reuleaux triangles (three circular arcs of radius w centred on the corners of an equilateral
   triangle of side w): not round. A true circle of the same width (diameter w) is shown dashed; the corners poke out of
   it (corner distance from the centroid w / sqrt(3) = 0.577 w > 0.5 w).
2. Rolling on a flat plate, the roller's centre bobs (between 0.423 w and 0.577 w above the plate) while a slab resting
   on top stays at height exactly w: "its height never changes: 1 roller width".
3. Between two parallel jaws the gap is w at every angle (constant width), "turned 0 to 360 degrees: the gap stays 1
   width".
4. Turning inside a square of side w it touches all 4 sides at every angle and sweeps 2 sqrt(3) + pi/6 - 3 = 0.98770 of
   the square: "98.8% cut", "only 4 tiny corners stay uncut". The live counter starts with the plunge cut of the bit's
   own shape, area (pi - sqrt(3))/2 w^2 = 70.5% of the square, and grows to 98.8% after 120 degrees of turning (the
   triangle repeats every 120 degrees, so further turning cuts nothing more).
5. A round drill of the same width (a disc of diameter w) cuts only pi/4 = 78.5% of the square.

Model: build/studio/reuleaux_model.py (support function, rolling kinematics, widths, square placement, raster swept
region). The film reads every position and number from it; qc.json display checks compare the HUD with the model each
frame (slab height, jaw gap, cut percentage, final 98.8%).

## Computed checks

Method 1: exact geometry of the support function (no simulation): widths, slab height, centre range.
Method 2: independent rasterised sweep with a polygon outline (shapely-free, plain numpy point-in-arcs test written
again here) for the swept fraction, compared with the closed form; Monte Carlo for the Reuleaux area.

```python
import math, random
import numpy as np

w = 1.0
R = w / math.sqrt(3)
V = [(R * math.cos(math.radians(a)), R * math.sin(math.radians(a))) for a in (90, 210, 330)]

def boundary(n=720):
    pts = []
    for i, (vx, vy) in enumerate(V):
        a0 = math.radians((90, 210, 330)[i] + 180 - 30)
        for j in range(n):
            a = a0 + math.radians(60) * j / n
            pts.append((vx + w * math.cos(a), vy + w * math.sin(a)))
    return np.array(pts)

B = boundary()

def turned(th):
    c, s = math.cos(th), math.sin(th)
    return np.stack([c * B[:, 0] - s * B[:, 1], s * B[:, 0] + c * B[:, 1]], 1)

# constant width: extent along every direction at every rotation
ws = []
for th in np.linspace(0, 2 * math.pi, 181):
    P = turned(th)
    for d in np.linspace(0, math.pi, 37):
        u = np.array([math.cos(d), math.sin(d)])
        proj = P @ u
        ws.append(proj.max() - proj.min())
assert abs(min(ws) - 1) < 1e-4 and abs(max(ws) - 1) < 1e-4

# rolling on the floor: the slab (top) is always w above the floor (lowest point), the centroid bobs
heights, centre = [], []
for th in np.linspace(0, 2 * math.pi, 2001):
    P = turned(th)
    heights.append(P[:, 1].max() - P[:, 1].min())
    centre.append(0 - P[:, 1].min())
assert abs(min(heights) - 1) < 1e-4 and abs(max(heights) - 1) < 1e-4
assert abs(min(centre) - (1 - R)) < 1e-4 and abs(max(centre) - R) < 1e-4    # 0.4226 .. 0.5774
assert R > 0.5 > 1 - R                                                       # corners poke out of the circle

# area of the Reuleaux triangle: Monte Carlo vs closed form (pi - sqrt 3)/2 = 0.7048 of the w x w square
random.seed(805)
inside = lambda x, y: all(math.hypot(x - vx, y - vy) <= w for vx, vy in V)
n = 400000
hits = sum(inside(random.uniform(-R, R), random.uniform(-R, R)) for _ in range(n))
area_mc = hits / n * (2 * R) ** 2
area = (math.pi - math.sqrt(3)) / 2
assert abs(area_mc - area) < 0.004 and round(100 * area, 1) == 70.5

# swept fraction of the square: raster sweep of the turned body placed against the left and bottom sides
g = (np.arange(500) + .5) / 500
X, Y = np.meshgrid(g, g)
cov = np.zeros_like(X, bool)
for th in np.linspace(0, 2 * math.pi / 3, 721):
    P = turned(th)
    ox, oy = -P[:, 0].min(), -P[:, 1].min()
    assert abs(P[:, 0].max() - P[:, 0].min() - 1) < 1e-4    # touches left and right sides
    c, s = math.cos(th), math.sin(th)
    m = np.ones_like(X, bool)
    for vx, vy in V:
        cx, cy = c * vx - s * vy + ox, s * vx + c * vy + oy
        m &= np.hypot(X - cx, Y - cy) <= w
    cov |= m
frac_raster = cov.mean()
frac_exact = 2 * math.sqrt(3) + math.pi / 6 - 3
assert abs(frac_raster - frac_exact) < 0.002, (frac_raster, frac_exact)
assert round(100 * frac_exact, 1) == 98.8 and round(100 * frac_raster, 1) == 98.8
# one more turn adds nothing (period 120 degrees)
assert round(100 * math.pi / 4, 1) == 78.5            # round drill of the same width
print("widths", min(ws), max(ws), "centre", min(centre), max(centre), "area", area, area_mc,
      "swept", frac_raster, frac_exact)
```

## Sources

- Wolfram MathWorld, "Reuleaux Triangle": a curve of constant width built from arcs centred on the vertices of an
  equilateral triangle; area (pi - sqrt 3) r^2 / 2; rotated inside a square it covers 2 sqrt 3 + pi/6 - 3 = 0.9877003907
  of it; the basis of the Harry Watts square drill bit (1917). https://mathworld.wolfram.com/ReuleauxTriangle.html
- OEIS A066666, "Decimal expansion of area cut out by a rotating Reuleaux triangle": 2 sqrt 3 + pi/6 - 3 =
  0.98770039073605346... https://oeis.org/A066666
- Wolfram Demonstrations Project, "A Rotating Reuleaux Triangle": https://demonstrations.wolfram.com/ARotatingReuleauxTriangle/
- Constant width and the level slab: a body of constant width w resting between two parallel lines always touches both,
  so a board on such rollers stays at height w (proved in the code above for every rotation).
