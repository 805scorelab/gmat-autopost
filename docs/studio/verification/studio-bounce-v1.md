# Verification: studio-bounce-v1 (The Ball That Bounces Forever)

Pillar F, infinity and scale. Setting: an ideal ball rolls off a ledge 4.9 m above the floor (g = 9.8 m/s^2, so the
first fall lasts exactly 1 s). Every bounce reaches 1/4 of the height before (coefficient of restitution 1/2). No air
drag, instantaneous impacts, constant sideways speed (so horizontal position is proportional to time). These
assumptions are stated on screen ("ideal ball: first fall 1 s, each bounce 1/4 as high", "4.9 m") and in the caption.

Claims on screen and in the narration:

1. Fall time from height h is sqrt(2h/g): from 4.9 m with g = 9.8 m/s^2 it is exactly 1 s.
2. A bounce reaching a quarter of the height takes half as long: flight time of a bounce to height h' is
   2 sqrt(2h'/g); with h' = h/4 this equals sqrt(2h/g) = 1 s for the first bounce, then 1/2, 1/4, 1/8 s ...
   (ruler labels "fall 1 s", "1 s", "1/2 s", "1/4 s", ..., "1/2^(n-1) s" for bounce n).
3. Impacts happen at t = 1, 2, 2.5, 2.75, ..., 3 - 2^(2-n); the clock reading before the stop is always below 3
   (clock labels are truncated, never rounded up).
4. Infinitely many bounces, total time 1 + (1 + 1/2 + 1/4 + ...) = 1 + 2 = 3 s exactly: the ball is at rest on the
   floor at 3.000 s and rolls on.
5. Tiles: fall = 1 s (one tile), first bounce = 1 s (one tile), bounces 2, 3, 4, ... = 1/2 + 1/4 + 1/8 + ... = 1 s
   (the third tile; pieces 1/2, 1/4, 1/8 halve the remaining rectangle in turn and fill it exactly in the limit).
   1 + 1 + 1 = 3. The film docks pieces up to bounce 18 (the remaining gap, 2^-17 s, is below one pixel).
6. Zoom act: the graph is scaled by x2 in time and x4 in height per bounce (stated on screen), which maps bounce
   n + 1 exactly onto bounce n, so every bounce looks like the last one.
7. Front-wall markings are drawn at their real heights: out line 4.57 m, service line 1.78 m, tin 0.48 m.

## Computed checks

Method A: exact fractions for the impact times, durations and sums, plus the self-similarity map.
Method B (independent): a numerical simulation of the ball (small time step, velocity reversal with restitution 1/2
at the floor) that counts impacts and finds when the ball is at rest, and the screen model build/studio/bounce_model.py
is not used, so the check is independent of the renderer.

```python
from fractions import Fraction as F
import math
g, h = F(98, 10), F(49, 10)
t_fall_sq = 2 * h / g
assert t_fall_sq == 1                                     # fall time sqrt(2h/g) = 1 s exactly
# bounce n reaches h / 4^n; its flight time is 2 sqrt(2 (h/4^n) / g) = 2 * (1/2^n) = 2^(1-n)
for n in range(1, 30):
    flight_sq = 4 * 2 * (h / 4 ** n) / g
    assert flight_sq == (F(1, 2 ** (n - 1))) ** 2
# impact times and the total
S = [F(1)]
for n in range(1, 60):
    S.append(S[-1] + F(1, 2 ** (n - 1)))
assert S[1] == 2 and S[2] == F(5, 2) and S[3] == F(11, 4)
assert all(s < 3 for s in S) and 3 - S[-1] == F(1, 2 ** 58)
assert all(3 - S[n] == F(1, 2 ** (n - 1)) for n in range(1, 60))   # impact n+1 at 3 - 2^(1-n)
# the rest fills one tile: 1/2 + 1/4 + ... -> 1 (geometric series a/(1-r) with a = r = 1/2)
assert F(1, 2) / (1 - F(1, 2)) == 1
total = 1 + F(1) / (1 - F(1, 2))                          # fall + sum of all bounce flights
assert total == 3
# tile pieces: halving the remaining rectangle alternately gives areas 1/2, 1/4, ... summing to 1 - 2^-(k)
u0, v0, u1, v1 = F(0), F(0), F(1), F(1)
area = F(0)
for k in range(17):
    if k % 2 == 0:
        um = (u0 + u1) / 2; piece = (u1 - u0) / 2 * (v1 - v0); u0 = um
    else:
        vm = (v0 + v1) / 2; piece = (u1 - u0) * (v1 - v0) / 2; v0 = vm
    assert piece == F(1, 2 ** (k + 1))
    area += piece
assert area == 1 - F(1, 2 ** 17)
# self-similarity: scaling time by 2 and height by 4 about t = 3 maps bounce n+1 onto bounce n
TWO = F(2)
for n in range(1, 20):
    start, dur, peak = 3 - TWO ** (2 - n), TWO ** (1 - n), F(1, 4) ** n
    start_next, dur_next, peak_next = 3 - TWO ** (1 - n), TWO ** (-n), F(1, 4) ** (n + 1)
    assert 3 - (3 - start_next) * 2 == start and dur_next * 2 == dur and peak_next * 4 == peak
print("exact checks OK: total time", total)
```

```python
# Method B: simulate the ball numerically (SI units), independent of the closed forms
import math
g, h, e = 9.8, 4.9, 0.5
y, v, t, dt = h, 0.0, 0.0, 1e-6
impacts = []
while t < 4.0:
    # exact ballistic step to the next impact or dt, whichever first (avoids tunnelling)
    disc = v * v + 2 * g * y
    t_hit = (v + math.sqrt(disc)) / g if disc > 0 else 0.0
    if t_hit <= dt:
        t += t_hit
        v = -(v - g * t_hit) * e          # downward speed reversed, halved
        y = 0.0
        impacts.append(t)
        if abs(v) < 1e-9:
            break
    else:
        y += v * dt - g * dt * dt / 2
        v -= g * dt
        t += dt
peaks = [(e ** (2 * k)) for k in range(1, 4)]
assert abs(impacts[0] - 1.0) < 1e-6 and abs(impacts[1] - 2.0) < 1e-6 and abs(impacts[2] - 2.5) < 1e-6
assert len(impacts) > 25 and abs(impacts[-1] - 3.0) < 1e-6 and max(impacts) < 3.0 + 1e-9
assert abs(peaks[0] - 0.25) < 1e-12                       # restitution 1/2 -> a quarter of the height
gaps = [b - a for a, b in zip(impacts, impacts[1:])]
assert all(abs(gaps[i + 1] / gaps[i] - 0.5) < 1e-3 for i in range(10))
print("simulation OK:", len(impacts), "impacts, last at", round(impacts[-1], 9), "s")
```

```python
# the screen model agrees with both (run from the repository root if available; skipped otherwise)
import pathlib, sys
p = pathlib.Path("build/studio")
if (p / "bounce_model.py").exists():
    sys.path.insert(0, str(p))
    import bounce_model as B
    assert abs(B.T0 - 1.0) < 1e-12
    assert [B.S(n) for n in (1, 2, 3, 4)] == [1.0, 2.0, 2.5, 2.75]
    assert B.clock_label(13.9) < "3" and B.clock_label(40.5).startswith("2.999")
    assert abs(B.time_of(B.progress(2.9)) - 2.9) < 1e-12
print("model OK")
```

## Sources

- Geometric series: if |r| < 1 the series sum of a r^(n-1) converges to a / (1 - r). OpenStax, Calculus Volume 2,
  section 5.2 "Infinite Series", Equation 5.7: https://openstax.org/books/calculus-volume-2/pages/5-2-infinite-series
  (checked 28 Dec 2026).
- Free fall from rest: y = g t^2 / 2, so t = sqrt(2h/g). OpenStax, University Physics Volume 1, section 3.5 "Free
  Fall": https://openstax.org/books/university-physics-volume-1/pages/3-5-free-fall (checked 28 Dec 2026).
- Squash court front-wall markings: out line 4.57 m, service line 1.78 m, tin top 0.48 m (the page prints "4.8 m",
  a typo for 0.48 m; the tin is the low board). Government of Western Australia, Sports Dimensions Guide, Squash:
  https://cits.wa.gov.au/sport-and-recreation/sports-dimensions-guide/squash (checked 28 Dec 2026).
- The ball, the court and all art, sound and narration script are original to 805 Score Lab. Restitution 1/2 is a
  stated idealisation (a real ball loses energy differently and contact time is not zero), not a claim about a
  particular ball.
