# Verification: studio-band-v1 (The Ant on the Stretching Band)

Pillar F, infinity and scale. Setting (stated on screen and in the caption): a rubber band starts 3 cm long. Every
second the ant first walks 1 cm along it, then the band stretches by 3 cm, evenly along its whole length (the ant and
the painted trail are carried with the rubber). Ideal band: it never breaks. Drawing not to scale (the ant is drawn
large).

Claims on screen and in the narration:

1. While the ant walks in second k the band is 3k cm long (3, 6, 9, ..., 33 cm), so that second's 1 cm is 1/(3k) of
   the band: 1/3, 1/6, 1/9, ... (labels "1/3", "1/6", "1/9" on the first three trail pieces).
2. Even stretching keeps every point's fraction of the way, so each trail piece keeps its share for ever.
3. Fraction covered after n seconds = H_n / 3. HUD percentages (one decimal, truncated, never rounded up):
   33.3, 50.0, 61.1, 69.4, 76.1, 81.6, 86.4, 90.5, 94.2, 97.6, then 100% when the ant reaches the end.
4. H_10 = 2.9290 < 3 <= H_11 = 3.0199: the ant reaches the end during second 11, on a 33 cm band, after 0.781 cm of
   that second's walk.
5. Oresme's grouping: steps 1 | 2 | 3-4 | 5-8 | 9-16. Shares: 1/3, then each later group is at least 1/6
   (1/6; 7/36 = 0.194; 0.212; 0.221). 1/3 + 4 x 1/6 = 1 band, so arrival is guaranteed by step 16 at the latest (it
   happens at 11). Every further group (17-32, 33-64, ...) adds at least 1/6 again, so the shares grow past any length:
   the ant reaches the end of any such band, whatever the start length and stretch (any positive values: the shares
   are U / (L0 + V (k - 1)), a harmonic-type series that diverges).
6. Caption only: a band 1 km long stretching 1 km every second with an ant at 1 cm per second is still crossed, after
   a number of seconds with 43,430 digits (discrete model: smallest n with H_n >= 100,000; continuous model:
   t = e^100000 - 1 seconds; both have 43,430 digits).

## Computed checks

Method A: exact fractions (Python's Fraction) for the shares, the running total, the arrival second, the HUD
percentages and Oresme's groups; the screen model build/studio/ant_model.py must agree.
Method B (independent): a step-by-step physical simulation in centimetres (no fractions, no harmonic numbers): the
ant's position on the band advances at 1 cm/s during each walk, then the band length grows by 3 cm over a stretch and
every position is scaled with it. It finds the arrival second and the distance walked in it, and the percentages.

```python
from fractions import Fraction as F
import math, sys, pathlib
# Method A: exact
def H(n): return sum((F(1, k) for k in range(1, n + 1)), F(0))
shares = [F(1, 3 * k) for k in range(1, 17)]
assert shares[:3] == [F(1, 3), F(1, 6), F(1, 9)]
cov = [sum(shares[:n], F(0)) for n in range(1, 17)]
assert all(c == H(n) / 3 for n, c in zip(range(1, 17), cov))
pct = [f"{int(c * 1000) / 10:.1f}" for c in cov[:10]]
assert pct == ["33.3", "50.0", "61.1", "69.4", "76.1", "81.6", "86.4", "90.5", "94.2", "97.6"], pct
assert H(10) < 3 <= H(11)
assert abs(float(H(10)) - 2.928968) < 1e-6 and abs(float(H(11)) - 3.019877) < 1e-6
k = next(n for n in range(1, 100) if H(n) >= 3)
assert k == 11 and 3 * k == 33
walk = (1 - H(10) / 3) * 33
assert abs(float(walk) - 0.7813492) < 1e-6
groups = [[1], [2], [3, 4], [5, 6, 7, 8], list(range(9, 17))]
gs = [sum((F(1, 3 * j) for j in g), F(0)) for g in groups]
assert gs[0] == F(1, 3) and gs[1] == F(1, 6) and gs[2] == F(7, 36)
assert all(s >= F(1, 6) for s in gs[1:])
assert gs[0] + 4 * F(1, 6) == 1 and sum(gs) >= 1
# every later doubling group 2^j+1 .. 2^(j+1) is at least 1/6
for j in range(1, 14):
    assert sum((F(1, 3 * i) for i in range(2 ** j + 1, 2 ** (j + 1) + 1)), F(0)) >= F(1, 6)
# general start length and stretch: shares U/(L0 + V(k-1)) are at least U/(max(L0,V) k), a harmonic series: no cap
for L0, V in ((3, 3), (100000, 100000), (5, 400)):
    m = max(L0, V)
    assert all(F(1, L0 + V * (kk - 1)) >= F(1, m * kk) for kk in range(1, 2000))
# cross-check with the 8.9e43421 years quoted by the source: log10(seconds)
assert abs(43421 + math.log10(8.9) + math.log10(365.25 * 86400) - 100000 / math.log(10)) < 0.2
# 1 km band, 1 km/s, ant 1 cm/s: need H_n >= 100000. H_n = ln n + gamma + 1/(2n) - ..., so log10 n = (1e5 - gamma)/ln 10
gamma = 0.5772156649015329
l10 = (100000 - gamma) / math.log(10)
assert int(l10) + 1 == 43430 and 0.15 < l10 - int(l10) < 0.25   # far from a digit boundary: 43,430 digits
lc = 100000 / math.log(10)                                         # continuous model: t = e^100000 - 1
assert int(lc) + 1 == 43430
# the screen model agrees
sys.path.insert(0, str(pathlib.Path.cwd() / "build" / "studio"))
import ant_model as A
assert A.ARRIVE_K == 11 and A.length(11) == 33 and A.last_walk_cm() == walk
assert [A.pct_floor(A.covered(n)) for n in range(1, 11)] == [p + "%" for p in pct]
assert [A.group_sum(g) for g in A.GROUPS] == gs
print("method A ok", pct, float(walk))
```

```python
# Method B: physical simulation in cm, independent of ant_model.py and of harmonic numbers
dt = 1e-5
L, x, t_walked = 3.0, 0.0, 0.0
pcts, arrive = [], None
for sec in range(1, 40):
    walked = 0.0
    while walked < 1.0 - 1e-12:                 # walk 1 cm at 1 cm/s
        step = min(dt, 1.0 - walked)
        x += step
        walked += step
        if x >= L:
            arrive = (sec, L, walked - (x - L))
            break
    if arrive:
        break
    pcts.append(int(x / L * 1000) / 10)
    n = 1000                                   # stretch by 3 cm in small even steps: every point scales with L
    for _ in range(n):
        newL = L + 3.0 / n
        x *= newL / L
        L = newL
assert arrive is not None
sec, Lb, w = arrive
assert sec == 11 and abs(Lb - 33.0) < 1e-6 and abs(w - 0.78135) < 1e-3, arrive
assert [f"{p:.1f}" for p in pcts] == ["33.3", "50.0", "61.1", "69.4", "76.1", "81.6", "86.4", "90.5", "94.2", "97.6"], pcts
print("method B ok", arrive)
```

## Sources
- Ant on a rubber rope: for constant rates the ant "will always be able to reach the end given sufficient time"; for a
  1 km rope stretching 1 km/s and an ant at 1 cm/s the page estimates about 8.9 x 10^43421 years (= about 10^43429.4
  seconds, a 43,430-digit number of seconds, matching our count); Martin Gardner's argument, Scientific American,
  reprinted in aha! Gotcha (1982): https://en.wikipedia.org/wiki/Ant_on_a_rubber_rope (checked 30 Dec 2026).
- E. W. Weisstein, "Harmonic Series", MathWorld: the series 1 + 1/2 + 1/3 + ... diverges; Oresme's proof groups the terms into blocks of 2, 4, 8, 16, ... each over 1/2:
  https://mathworld.wolfram.com/HarmonicSeries.html (checked 30 Dec 2026).
- E. W. Weisstein, "Harmonic Number", MathWorld: H_n = ln n + gamma + 1/(2n) - ... (asymptotic used for the 43,430
  digit count): https://mathworld.wolfram.com/HarmonicNumber.html (checked 30 Dec 2026).
- Nicole Oresme, Quaestiones super geometriam Euclidis (about 1350), the first known proof that the harmonic series
  diverges (grouping into blocks of at least one half); summarised at
  https://en.wikipedia.org/wiki/Harmonic_series_(mathematics) (checked 30 Dec 2026).
