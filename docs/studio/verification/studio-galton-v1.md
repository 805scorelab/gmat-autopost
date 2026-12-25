# Verification record: studio-galton-v1 (The Board That Counts)

Claims on screen and in the narration:
1. "Why does a random marble drop build a bell curve?" / HUD "WHY A BELL?", "random marbles, ten rows of pins": a
   board with 10 rows of pins (row r has r + 1 pins); at each pin a marble goes one step left or right; the bins at
   the bottom collect the marbles. Act 1 drops 400 marbles with fair random bounces (seeded, seed 805).
2. "Ten rows of pins: one thousand and twenty-four paths." / HUD "2^10 = 1,024 PATHS", "2 choices at each of 10
   rows": a path is a sequence of 10 left/right choices, so there are 2^10 = 1,024 different paths.
3. "Send every path once. The middle bin holds two hundred fifty-two." / HUD "PATHS SENT: n / 1,024", "each path
   exactly once"; bin counters end at 1, 10, 45, 120, 210, 252, 210, 120, 45, 10, 1. A path ends in bin k (counted
   from the left, k = 0..10) when it has exactly k rights, so bin k receives C(10, k) marbles.
4. "Each pin adds up the two pins above it." / HUD "ROUTES TO EACH PIN", "add the two above: Pascal's triangle": the
   tile at pin (r, j) shows C(r, j), the number of different routes from the top pin to it, which is the sum of the
   two tiles above it (C(r-1, j-1) + C(r-1, j)); the bottom row of the bins repeats row 10.
5. "So a random marble lands in the middle about one time in four." / HUD "MIDDLE: 252 OF 1,024", "24.6%: just under
   1 in 4"; labels "gold: the 252 middle marbles", "the top quarter: 256 seats, 252 gold", "assumes a fair 50/50
   bounce at every pin": with independent fair bounces every path has probability 1/1,024, so P(middle) = 252/1,024
   = 0.24609... (24.6%), just under 1/4 = 256/1,024. The 32 x 32 square holds all 1,024 beads.
Why a bell: the bin counts C(10, k) rise to the middle and fall symmetrically; random marbles land in bin k with
probability C(10, k)/1,024, so a large random drop piles up close to these proportions (Galton's quincunx).

## Computed checks

Method 1: brute force over all 1,024 left/right sequences (literal paths through the pins), plus a Monte Carlo
simulation of random fair bounces. Method 2: Pascal's recurrence built row by row, compared with math.comb and the
film's own model (paths as 10-bit numbers, bin = number of rights).

```python
from itertools import product
from fractions import Fraction
import random
paths = list(product((0, 1), repeat=10))
assert len(paths) == 1024 == 2 ** 10
bins = [0] * 11
for p in paths:
    bins[sum(p)] += 1
assert bins == [1, 10, 45, 120, 210, 252, 210, 120, 45, 10, 1]
# routes to pin (r, j): count distinct prefixes of length r with j rights
for r in range(10):
    for j in range(r + 1):
        routes = len({p[:r] for p in paths if sum(p[:r]) == j})
        left = len({p[:r - 1] for p in paths if sum(p[:r - 1]) == j - 1}) if r and j >= 1 else 0
        up = len({p[:r - 1] for p in paths if sum(p[:r - 1]) == j}) if r and j <= r - 1 else 0
        if r:
            assert routes == left + up
p_mid = Fraction(bins[5], 1024)
assert p_mid == Fraction(63, 256) and round(float(p_mid) * 100, 1) == 24.6 and p_mid < Fraction(1, 4)
assert 1024 // 4 == 256 and 256 - 252 == 4 and 32 * 32 == 1024
rng = random.Random(805)
N = 200000
mid = sum(1 for _ in range(N) if sum(rng.getrandbits(1) for _ in range(10)) == 5)
assert abs(mid / N - 252 / 1024) < 0.005, mid / N
print("method 1 ok", mid / N)
```

```python
import math
row = [1]
rows = [row]
for r in range(1, 11):
    row = [1] + [row[i - 1] + row[i] for i in range(1, r)] + [1]
    rows.append(row)
assert rows[10] == [math.comb(10, k) for k in range(11)]
assert all(rows[r][j] == math.comb(r, j) for r in range(11) for j in range(r + 1))
assert max(rows[9]) == 126 and sum(rows[10]) == 1024
# the film's model: path p as a 10-bit number, bit r = direction at pin row r, bin = popcount
model = [0] * 11
for p in range(1024):
    model[bin(p).count("1")] += 1
assert model == rows[10]
# symmetric rise and fall (the bell's shape)
assert model == model[::-1] and all(model[k] < model[k + 1] for k in range(5))
print("method 2 ok")
```

The film also checks itself every frame (qc.json numeric_integrity and display()): each bin counter equals the beads
resting in that bin, the HUD's paths-sent number equals the beads released, and once all beads rest the counts equal
row 10 of Pascal's triangle.

## Sources
- Francis Galton, Natural Inheritance (London: Macmillan, 1889), chapter V, the apparatus page (frame with rows of
  pins in a quincunx, shot deflected one step right or left at each pin, the stacks in the compartments approximate
  the curve of frequency), read 25 Dec 2026:
  https://galton.org/cgi-bin/searchImages/search/books/natural-inheritance/pages/natural-inheritance_0071.htm
- UCL Science Collections, "The 'Quincunx'" (Galton's device: "pins arranged in a 'quincunx' diamond pattern cause
  lead shot to be dispersed into the bell-shaped curve"), read 25 Dec 2026:
  https://www.ucl.ac.uk/engage/museums-collections/ucl-science-collections/highlights-ucl-science-collections/quincunx
- OEIS wiki, "Pascal triangle" (recurrence T(n, d) = T(n-1, d-1) + T(n-1, d); row 10 = 1, 10, 45, 120, 210, 252,
  210, 120, 45, 10, 1), read 25 Dec 2026: https://oeis.org/wiki/Pascal_triangle
- All numbers on screen are recomputed above (exact integers and fractions, two methods, plus a 200,000-drop
  simulation).
