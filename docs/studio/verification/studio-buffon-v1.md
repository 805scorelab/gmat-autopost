# Verification: studio-buffon-v1 ("Matches That Find Pi", Buffon's needle with the ring proof)

Claims on screen and in the narration:
1. Matches exactly as long as the floorboards are wide, thrown at random: the share that crosses a seam tends to 2/pi,
   so 2 x throws / crossings tends to pi.
2. The film's own experiment (100,000 throws, seed 805 fixed before the first run): 63,759 crossings,
   2 x 100,000 / 63,759 = 3.1368..., shown as "3.14" (2 decimals; error 0.0048). Every intermediate count and estimate
   on screen is the running value of the same experiment (it wobbles, e.g. 3.52 at 51 throws, 3.05 at about 2,100).
3. A ring one board wide has circumference pi board widths = pi match lengths (shown as 1, 2, 3 and 0.14).
4. Wherever that ring lies, it meets the seams at exactly 2 points (one seam cut twice, or two seams touched once each
   in the measure-zero tangent case).
5. Expected cuts are proportional to length for any curve (linearity of expectation; Barbier 1860), so pi match lengths
   -> 2 cuts always, one match -> 2/pi cuts on average. With length = width a straight match never cuts two seams
   (except with probability 0), so cuts = crossings.

Assumptions shown: "each match is one board wide"; random throws (position and angle uniform); a match is treated as a
segment (no thickness).

## Computed checks

Method 1: exact integral of the crossing probability. Method 2: the film's own seeded experiment recomputed from scratch
with a different crossing test. Method 3: an independent Monte Carlo with another generator and seed. Method 4: the ring
property by sampling, and the linearity argument checked on a polyline "noodle".

```python
import math
from fractions import Fraction
import numpy as np
from scipy import integrate

# method 1: P(cross) = (1/pi) * integral_0^pi |cos(phi)| dphi  (offset uniform, half-extent |cos phi|/2 on each side)
p, err = integrate.quad(lambda ph: abs(math.cos(ph)) / math.pi, 0, math.pi)
assert abs(p - 2 / math.pi) < 1e-10, p

# method 2: the film's experiment, recomputed (same seed, same draw order as build/studio/buffon_v1.py)
N = 100_000
rng = np.random.default_rng(805)
u = rng.random(N)
phi = rng.random(N) * math.pi
x0 = u - 0.5 * np.cos(phi)               # endpoint x, board seams at integers, board 0 = [0, 1)
x1 = u + 0.5 * np.cos(phi)
crosses = np.floor(np.minimum(x0, x1)) != np.floor(np.maximum(x0, x1))
c = int(crosses.sum())
assert c == 63759, c
est = Fraction(2 * N, c)
assert f"{float(est):.2f}" == "3.14" and abs(float(est) - math.pi) < 0.005
print("film experiment:", c, "crossings,", float(est))
# the intermediate values quoted in the record
cum = np.cumsum(crosses)
assert f"{2 * 51 / cum[50]:.2f}" == "3.52"

# method 3: independent Monte Carlo (different generator and seed), 4 million throws
r2 = np.random.Generator(np.random.PCG64DXSM(2026))
M = 4_000_000
xc = r2.random(M) * 10
ang = r2.random(M) * math.pi
h = 0.5 * np.abs(np.cos(ang))
k = np.floor(xc - h) != np.floor(xc + h)
pe = k.mean()
assert abs(pe - 2 / math.pi) < 4 * math.sqrt(pe * (1 - pe) / M), pe
assert abs(2 / pe - math.pi) < 0.01

# claim 3: ring of diameter 1 (one board) has circumference pi; pi - 3 = 0.14 to 2 decimals
assert f"{math.pi - 3:.2f}" == "0.14"

# claim 4: any position of the ring meets the seams at exactly 2 points (sampled centres, sign-change count)
th = np.linspace(0, 2 * math.pi, 200_001)
for cx in np.random.default_rng(1).random(500) * 7:
    xs = cx + 0.5 * np.sin(th)
    pts = int(np.sum(np.floor(xs[1:]) != np.floor(xs[:-1])))
    assert pts == 2, (cx, pts)

# claim 5: linearity: a random polyline of total length 3 (three unit segments joined at random angles) crosses
# 3 x 2/pi times on average, and a closed ring of length pi exactly 2
r3 = np.random.default_rng(9)
T = 400_000
cx = r3.random(T)
a = r3.random((T, 3)) * 2 * math.pi
x = np.concatenate([cx[:, None], cx[:, None] + np.cumsum(np.cos(a), 1)], 1)
cuts = np.abs(np.floor(x[:, 1:]) - np.floor(x[:, :-1])).sum(1)
assert abs(cuts.mean() - 3 * 2 / math.pi) < 0.01, cuts.mean()
print("all checks pass")
```

## Sources

- G.-L. Leclerc, Comte de Buffon, "Essai d'arithmétique morale", Supplément à l'Histoire naturelle, t. IV (1777),
  section XXIII (the needle/"franc-carreau" problem); English translation by R. J. Pulskamp:
  https://gtfp.cs.rhul.ac.uk/pulskamp/Buffon/buffon.html (checked 23 Dec 2026).
- J.-É. Barbier, "Note sur le problème de l'aiguille et le jeu du joint couvert", Journal de mathématiques pures et
  appliquées, 2e série, t. 5 (1860), 273-286: https://www.numdam.org/item/JMPA_1860_2_5__273_0/ (checked 23 Dec 2026).
  The proof that expected crossings depend only on length (the "noodle" argument the film animates).
- Encyclopedia of Mathematics, "Buffon, Georges-Louis Leclerc": https://encyclopediaofmath.org/wiki/Buffon,_Georges-Louis_Leclerc

No historical claim (names, dates) appears on screen or in the narration; the caption names "Buffon's needle".
