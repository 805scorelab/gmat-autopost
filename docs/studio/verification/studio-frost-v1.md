# Verification: studio-frost-v1 (The Snowflake With No End)

Pillar F, infinity and scale (the Koch snowflake). Claims on screen and in the narration:

1. Start: an equilateral triangle (side 1, area 1 "triangle"). Each step replaces every edge by four edges a third as
   long (the middle third becomes the two sides of an outward equilateral spike). Edges: 3, 12, 48, 192, 768, 3,072
   after steps 0 to 5. Length in sides of the first triangle: 3, 4.00, 5.33, 7.11, 9.48, 12.64; every step multiplies
   the length by 4/3 ("one third longer"). The HUD adds 3 edges and (1/3)^(n+1) sides for each edge that finishes
   during step n+1, so it lands exactly on these values.
2. Unrolled, the step-5 edge is 12.64 sides of the first triangle (12 gold ticks). After step 20 it is
   3 x (4/3)^20 = 945.9, shown as 946 sides; the length grows without bound ("never ends").
3. Area: step k adds 3 x 4^(k-1) spikes, each (1/9)^k of the first triangle: 3 of 1/9, 12 of 1/81, 48 of 1/729,
   192 of 1/6,561, 768 of 1/59,049. Running area 1.333, 1.481, 1.547, 1.577, 1.590. The total is
   1 + (1/3) / (1 - 4/9) = 1 + 3/5 = 8/5 = 1.6 in the limit and stays below 1.6 at every step ("never passes 1.6").
4. The whole snowflake stays inside the circle through the first triangle's corners, whose area is
   4 pi / (3 sqrt 3) = 2.418 triangles ("circle 2.42").
5. Area label under the CTA: after step n the area is 1 + (3/5)(1 - (4/9)^n), shown truncated (never rounded up) to
   6 decimals: step 13: 1.599984, step 20: 1.599999. Bar labels while each step lands: +1/3, +4/27, +16/243.
6. Edge bar under the CTA: after step n the edge is 3 x (4/3)^n sides (step 7: 22.47 -> "22", step 12: 95.3 -> "95",
   step 20: 945.9 -> "946").

Assumption: the idealised mathematical snowflake (a real ice crystal has a smallest scale); the film shows 5 steps.

## Computed checks

Method A: exact rational formulas. Method B (independent): the polygon itself is built in floating point for steps
0 to 5 (each edge replaced by 4), and its edge count, length (sum of segment lengths) and shoelace area are measured,
together with the largest distance from the centre.

```python
from fractions import Fraction as F
import math

# Method A: exact formulas
edges = [3 * 4 ** n for n in range(6)]
per = [F(3) * F(4, 3) ** n for n in range(6)]
add = [F(3 * 4 ** (k - 1), 9 ** k) for k in range(1, 6)]
area = [1 + sum(add[:n]) for n in range(6)]
assert edges == [3, 12, 48, 192, 768, 3072]
assert [f"{float(p):.2f}" for p in per] == ["3.00", "4.00", "5.33", "7.11", "9.48", "12.64"]
assert [f"{float(a):.3f}" for a in area[1:]] == ["1.333", "1.481", "1.547", "1.577", "1.590"]
assert add[0] == F(1, 3) and [3 * 4 ** (k - 1) for k in range(1, 6)] == [3, 12, 48, 192, 768]
assert [9 ** k for k in range(1, 6)] == [9, 81, 729, 6561, 59049]
limit = 1 + F(1, 3) / (1 - F(4, 9))
assert limit == F(8, 5)
assert all(1 + sum(F(3 * 4 ** (k - 1), 9 ** k) for k in range(1, n + 1)) < F(8, 5) for n in range(0, 60))
assert round(3 * (4 / 3) ** 20) == 946 and round(3 * (4 / 3) ** 7) == 22 and round(3 * (4 / 3) ** 12) == 95
assert f"{4 * math.pi / (3 * math.sqrt(3)):.2f}" == "2.42"

# Method B: build the polygon and measure it
R = 1 / math.sqrt(3)                       # circumradius of a side-1 triangle
P = [(R * math.cos(a), -R * math.sin(a)) for a in (math.pi / 2, math.pi / 2 - 2 * math.pi / 3, math.pi / 2 - 4 * math.pi / 3)]

def step(P):
    out = []
    for i in range(len(P)):
        (ax, ay), (bx, by) = P[i], P[(i + 1) % len(P)]
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy)
        nx, ny = dy / L, -dx / L
        h = L / 3 * math.sqrt(3) / 2
        out += [(ax, ay), (ax + dx / 3, ay + dy / 3), (ax + dx / 2 + nx * h, ay + dy / 2 + ny * h), (ax + 2 * dx / 3, ay + 2 * dy / 3)]
    return out

def shoelace(P):
    return abs(sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))) / 2

A0 = shoelace(P)
for n in range(6):
    if n:
        P = step(P)
    length = sum(math.dist(P[i], P[(i + 1) % len(P)]) for i in range(len(P)))
    assert len(P) == edges[n]
    assert abs(length - float(per[n])) < 1e-9
    assert abs(shoelace(P) / A0 - float(area[n])) < 1e-9
    assert max(math.hypot(x, y) for x, y in P) <= R + 1e-12      # inside the circle
# area under the CTA, truncated to 6 decimals, and the landing labels
import math as _m
def trunc6(x):
    return _m.floor(x * 10 ** 6) / 10 ** 6
for n in range(6, 21):
    exact = 1 + sum(F(3 * 4 ** (k - 1), 9 ** k) for k in range(1, n + 1))
    assert exact == 1 + F(3, 5) * (1 - F(4, 9) ** n) and exact < F(8, 5)
    assert trunc6(float(exact)) < 1.6
assert f"{trunc6(float(1 + F(3, 5) * (1 - F(4, 9) ** 13))):.6f}" == "1.599984"
assert f"{trunc6(float(1 + F(3, 5) * (1 - F(4, 9) ** 20))):.6f}" == "1.599999"
assert add[:3] == [F(1, 3), F(4, 27), F(16, 243)]
print("ok")
```

## Sources

- Helge von Koch, "Sur une courbe continue sans tangente, obtenue par une construction géométrique élémentaire",
  Arkiv för Matematik, Astronomi och Fysik 1 (1904), 681-702 (the original construction).
- Eric W. Weisstein, "Koch Snowflake", MathWorld (Wolfram Research): https://mathworld.wolfram.com/KochSnowflake.html
  (edge count 3 x 4^n, length 3 x (4/3)^n, area limit 8/5 of the initial triangle).
- Everything on screen is recomputed above from the construction; the film's own model is build/studio/koch_model.py.
