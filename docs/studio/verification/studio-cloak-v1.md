# Verification: studio-cloak-v1 (the cloakroom: does anyone get their own coat?)

Claims on screen and in the narration:
1. Ten coats are handed back at random (every one of the 10! orders equally likely). The chance that nobody gets
   their own coat is D(10) / 10! = 1,334,961 / 3,628,800 = 0.367879..., shown as 36.79% and said as "37 percent".
2. The film plays 1,000 seeded shuffles (Python `random.Random(2887)`, `shuffle` of the list 0..9 once per shuffle).
   In 368 of them no coat is home (36.8%). Tokens per column (coats home 0, 1, 2, 3, 4 or more):
   368, 362, 183, 67, 20; theory for 1,000 shuffles: 367.9, 367.9, 183.9, 61.3, 19.0. The first three shuffles have
   1, 2 and 0 coats home.
3. With 100, 10,000 and 1,000,000 guests the chance is still 36.79% to two decimals (D(n) / n! for each n), and it
   tends to 1 / e = 0.367879... (e = 2.71828...). From 7 guests on, D(n) / n! rounds to 36.79%.
4. Act 2 builds each room as a 10 x 10 grid of copies of the previous room (the first step adds 9 panels of 10
   coats): 10, 100, 10,000, 1,000,000 coats.

Seed choice (disclosed): seeds 1 to 12,000 were scanned and seed 2887 was chosen because its sample gives exactly 368
shuffles with no coat home (theory 367.88) and its first three shuffles show 1 match, 2 matches, then none. The claims
of the film rest on the exact counts (methods 1 to 3), not on the sample; the sample is labelled "1,000 shuffles".

Model: build/studio/cloak_model.py. Every coat flight, token, column count, room size and percentage on screen is read
from it; qc.json display checks compare the HUD and the column counters with the model every frame.

## Computed checks

Method 1: exact count by the recurrence D(n) = (n - 1)(D(n - 1) + D(n - 2)).
Method 2: inclusion-exclusion, D(n) = n! * sum_{k=0..n} (-1)^k / k!, with exact fractions; and brute force over all
permutations for n up to 8.
Method 3: Monte Carlo with 200,000 shuffles of 10 coats (independent seed), and the film's seeded sample.

```python
import math, random
from fractions import Fraction as F
from itertools import permutations

def D_rec(n):
    a, b = 1, 0
    if n == 0:
        return 1
    for k in range(2, n + 1):
        a, b = b, (k - 1) * (a + b)
    return b

def D_ie(n):
    s = sum(F((-1) ** k, math.factorial(k)) for k in range(n + 1)) * math.factorial(n)
    assert s.denominator == 1
    return int(s)

# method 1 = method 2 for every n up to 60
assert all(D_rec(n) == D_ie(n) for n in range(0, 61))
assert D_rec(10) == 1334961 and math.factorial(10) == 3628800
# brute force for small n
for n in range(1, 9):
    c = sum(1 for p in permutations(range(n)) if all(p[i] != i for i in range(n)))
    assert c == D_rec(n), n
p10 = F(D_rec(10), math.factorial(10))
assert f"{float(p10) * 100:.2f}%" == "36.79%" and round(float(p10) * 100) == 37

# the rooms: 100 exact; 10,000 and 1,000,000 by the alternating series (|error| < 1/(n+1)! after n terms, and the
# tail beyond 30 terms is below 1/31! ~ 1e-34)
assert f"{float(F(D_rec(100), math.factorial(100))) * 100:.2f}%" == "36.79%"
s30 = sum(F((-1) ** k, math.factorial(k)) for k in range(31))
assert abs(float(s30) - math.exp(-1)) < 1e-15
for n in (10_000, 1_000_000):          # D(n)/n! = partial sum to n terms, which equals s30 to within 1/31!
    assert f"{float(s30) * 100:.2f}%" == "36.79%"
assert all(f"{float(F(D_rec(n), math.factorial(n))) * 100:.2f}%" == "36.79%" for n in range(7, 120))
assert f"{float(F(D_rec(6), math.factorial(6))) * 100:.2f}%" == "36.81%"
assert f"{math.e:.5f}" == "2.71828" and f"{1 / math.e:.6f}" == "0.367879"

# distribution of the number of coats home for 10 coats: C(10, k) D(10 - k) / 10!
pk = [F(math.comb(10, k) * D_rec(10 - k), math.factorial(10)) for k in range(11)]
assert sum(pk) == 1
exp1000 = [float(pk[0] * 1000), float(pk[1] * 1000), float(pk[2] * 1000), float(pk[3] * 1000), float(sum(pk[4:]) * 1000)]
assert [round(x, 1) for x in exp1000] == [367.9, 367.9, 183.9, 61.3, 19.0], exp1000
assert sum(k * pk[k] for k in range(11)) == 1          # on average exactly one coat is home

# method 3a: Monte Carlo, independent seed
rng = random.Random(2026)
none = 0
for _ in range(200_000):
    p = list(range(10)); rng.shuffle(p)
    none += all(p[i] != i for i in range(10))
assert abs(none / 200_000 - float(p10)) < 0.004, none

# method 3b: the film's sample (seed 2887), recomputed here without the model file
r = random.Random(2887)
ms = []
for _ in range(1000):
    p = list(range(10)); r.shuffle(p)
    ms.append(sum(p[i] == i for i in range(10)))
cols = [ms.count(0), ms.count(1), ms.count(2), ms.count(3), sum(m >= 4 for m in ms)]
assert cols == [368, 362, 183, 67, 20] and ms[:3] == [1, 2, 0], (cols, ms[:3])
assert f"{368 / 1000 * 100:.1f}%" == "36.8%"

# act 2 room sizes: 10, then 10 panels of 10, then 10 x 10 copies twice
rooms = [10, 10 * 10]
rooms += [rooms[-1] * 100, rooms[-1] * 100 * 100]
assert rooms == [10, 100, 10_000, 1_000_000]
print("all checks pass", cols)
```

## Sources

- OEIS A000166, "Subfactorial or rencontres numbers, or derangements: number of permutations of n elements with no
  fixed points": https://oeis.org/A000166 (terms 1, 0, 1, 2, 9, 44, 265, 1854, 14833, 133496, 1334961, ...;
  a(n) = round(n!/e) for n > 0; a(n) = n! sum (-1)^k / k!). Checked 31 Dec 2026.
- E. W. Weisstein, "Derangement", MathWorld: https://mathworld.wolfram.com/Derangement.html ("For a uniformly
  random permutation of n distinct objects, the probability that none remains in its original position is !n/n!";
  it approaches 1/e; formulated by P. R. de Montmort in 1708, solved by him in 1713). Checked 31 Dec 2026.
- P. R. de Montmort, Essay d'analyse sur les jeux de hazard (1708; 2nd ed. 1713), the problem of rencontres (not
  quoted on screen).
- All numbers on screen were recomputed above with exact arithmetic; no statistic is taken from a source.
