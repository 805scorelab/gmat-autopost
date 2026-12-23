# Verification: studio-gears-v1 ("One lap, two turns", the coin rotation paradox with gears)

Claims on screen and in the narration:
1. A gear rolled once around an identical fixed gear (outside, no slipping) makes 2 full turns.
2. Halfway around it has already made exactly 1 turn (and the hand tip touches the fixed gear there: the cusp of the cardioid).
3. Rolled along a straight track of the same length (the fixed gear's pitch circumference) it makes exactly 1 turn.
4. Curling that straight track back into the circle, with the gear riding on its end, adds exactly 1 more turn
   (the end tangent turns through curvature x length = (1/R) x 2 pi R = 2 pi).
5. Around a fixed gear 3 times bigger (45 teeth vs 15) it makes 4 turns, not 3. General rule: turns = R/r + 1.
6. The traced curves: a cardioid (equal gears, 1 cusp) and a 3-cusped epicycloid (ratio 3).

Model used by the film (build/studio/gears_v1.py): a rolling gear of pitch radius r on a track of curvature k, at arc
length s from the anchor. Orientation (clockwise, from straight up) psi = s/r + k*s; centre = track point + r * outward
normal. A lap around a gear of radius R is k = 1/R, s from 0 to 2 pi R. Tooth counts 15 / 15 / 45 with one module,
so pitch radii 135 / 135 / 405 world px.

## Computed checks

Method 1: closed form psi = theta * (R + r) / r. Method 2: an independent numerical integration of rolling without
slipping (the velocity of the contact point is zero) with a time step, counting the gear's turns from the rotation of a
material point, not from the formula. Method 3: tooth counting (teeth passed / teeth on the gear, plus one lap of the
frame). Exact arithmetic with fractions where possible.

```python
from fractions import Fraction as F
import math

def closed_form(R, r):
    return F(R + r, r)                      # turns per lap, exact

def integrate(R, r, dalpha=1e-5):
    # rigid-body kinematics without the formula: rotate the gear by a small angle about the current contact point
    # (the instantaneous centre of a gear rolling without slipping), re-find the contact point on the fixed gear,
    # repeat until the centre has gone once around; turns = total rotation applied / 2 pi
    cx, cy = 0.0, -(R + r)                  # fixed centre at the origin, y down; start on top
    total, th = 0.0, 0.0
    while th < 2 * math.pi:
        d = math.hypot(cx, cy)
        px, py = cx * R / d, cy * R / d     # contact point on the fixed pitch circle
        ca, sa = math.cos(dalpha), math.sin(dalpha)
        dx, dy = cx - px, cy - py
        cx, cy = px + dx * ca - dy * sa, py + dx * sa + dy * ca   # clockwise on screen (y down)
        total += dalpha
        th = math.atan2(cx, -cy) % (2 * math.pi) if total > 1e-3 else 0.0
        if total > 1e-3 and th < 1e-4:
            break
    return total / (2 * math.pi)

def teeth(Nf, Nm):
    return F(Nf, Nm) + 1                    # teeth rolled over / teeth per turn, plus the lap of the frame

for (R, r, Nf, Nm, expect) in ((135, 135, 15, 15, 2), (405, 135, 45, 15, 4)):
    a = closed_form(R, r)
    b = integrate(R, r)
    c = teeth(Nf, Nm)
    assert a == expect and c == expect and abs(b - expect) < 1e-3, (a, b, c)
    print(R, r, "turns per lap:", a, round(b, 12), c)

# claim 2: halfway (theta = pi) on equal gears -> psi = 2 pi exactly, and the hand points at the fixed centre (cusp)
R = r = 135
th = math.pi
psi = th * (R + r) / r
assert abs(psi - 2 * math.pi) < 1e-12
centre = ((R + r) * math.sin(th), -(R + r) * math.cos(th))           # fixed centre at (0, 0), y down, clockwise
tip = (centre[0] + r * math.sin(psi), centre[1] - r * math.cos(psi))
assert abs(math.hypot(*tip) - R) < 1e-9                               # tip on the fixed pitch circle: the cusp

# claim 3: straight track of length 2 pi R (R = r): turns = length / circumference = 1
assert F(2 * 135, 2 * 135) == 1

# claim 4: curling a track of length L = 2 pi R to curvature 1/R turns its end tangent by L / R = 2 pi
L = 2 * math.pi * 135
assert abs(L * (1 / 135) - 2 * math.pi) < 1e-12

# claim 5 for any ratio: numerical simulation of a material point on the rim, counting full turns
def sim_turns(R, r, n=360000):
    last, turns = math.atan2(-1.0, 0.0), 0.0          # the rim point starts straight up
    for i in range(1, n + 1):
        th = 2 * math.pi * i / n
        cx, cy = (R + r) * math.sin(th), -(R + r) * math.cos(th)
        # rim point found from the no-slip arc condition: arc rolled on the fixed gear = arc unrolled on the gear
        psi = th + R * th / r               # frame rotation + rolled arc / r
        ang = math.atan2(-math.cos(psi), math.sin(psi))
        d = (ang - last + math.pi) % (2 * math.pi) - math.pi
        turns += d / (2 * math.pi)
        last = ang
    return turns
assert abs(sim_turns(405, 135) - 4) < 1e-6 and abs(sim_turns(135, 135) - 2) < 1e-6

# claim 6: cusps of the epicycloid = R / r (local minima of the tip's distance that touch the fixed pitch circle)
for R, r, k in ((135, 135, 1), (405, 135, 3)):
    n = 72000
    dist = []
    for i in range(n):
        th = 2 * math.pi * i / n
        psi = th * (R + r) / r
        cx, cy = (R + r) * math.sin(th), -(R + r) * math.cos(th)
        dist.append(math.hypot(cx + r * math.sin(psi), cy - r * math.cos(psi)) - R)
    cusps = sum(1 for i in range(n) if dist[i] <= dist[i - 1] and dist[i] < dist[(i + 1) % n] and dist[i] < 1e-3)
    print("ratio", R // r, "cusps", cusps)
    assert cusps == k
print("all checks pass")
```

The film itself asserts the same model every frame (qc.json numeric checks: the counter shown = floor of the model's
turns; the hand's drawn angle = psi), and module-level asserts in build/studio/gears_v1.py recompute claims 1-5.

## Sources
- Eric W. Weisstein, "Epicycloid", MathWorld (Wolfram Research): https://mathworld.wolfram.com/Epicycloid.html
  (a circle of radius b rolling outside a circle of radius a; a = b gives the cardioid, a/b = n gives n cusps).
- Eric W. Weisstein, "Cardioid", MathWorld: https://mathworld.wolfram.com/Cardioid.html (the epicycloid with one cusp).
- "Coin rotation paradox", Wikipedia: https://en.wikipedia.org/wiki/Coin_rotation_paradox (a coin rolled around an
  identical coin makes two rotations; in general 1 + R/r). Used only as a cross-check; every number is recomputed above.
- No statistics, survey results or audience claims are made in the film or caption. The 1982 SAT story about this
  paradox is deliberately not used (not verified against a primary source today).
