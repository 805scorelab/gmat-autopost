# Verification: studio-capsule-v1 (the capsule machine: how many capsules for all six charms?)

Claims on screen and in the narration:
1. Six charms; each capsule holds one of them at random (each equally likely, capsules independent).
2. The film plays one seeded run, labelled "this run": Python `random.Random(365)`, `randrange(6)` per capsule until all
   six charms are found. It takes 15 capsules: charms 5, 2, 5, 1, 2, 4, 1, 4, 3, 4, 3, 5, 4, 1, 0. The waits for the
   1st to 6th new charm are 1, 1, 2, 2, 3, 6 capsules; the last charm alone took 6 capsules. 9 capsules gave doubles.
3. With k charms still missing, only k capsules in 6 give a new one, so the wait averages 6/k capsules:
   6/6, 6/5, 6/4, 6/3, 6/2, 6/1 = 1, 1.2, 1.5, 2, 3, 6.
4. On average all six take 6/6 + 6/5 + 6/4 + 6/3 + 6/2 + 6/1 = 6 x (1 + 1/2 + ... + 1/6) = 14.7 capsules (exact).
5. The last charm alone averages 6 capsules, the same as the guess of 6 for the whole set; the first four together
   average 5.7.
6. HUD line in the last wait: "5 of 6 found: only 1 capsule in 6 is new" (chance 1/6 per capsule).
7. Side fact (caption only): the chance that just 6 capsules give all six is 6!/6^6 = 1.5%.
8. Caption: with 10 charms the average is 10 x (1 + 1/2 + ... + 1/10) = 29.3 capsules.

Seed choice (disclosed): seeds 1 to 19,999 were scanned for a run of exactly 15 capsules (the whole number nearest the
14.7 average) whose waits rise 1, 1, 2, 2, 3, 6; seed 365 was the first such seed. The claims of the film rest on the
exact averages (methods 1 and 2), not on the run, which is shown as one example.

Model: build/studio/capsule_model.py. Every capsule, charm, count, wait column, average bar and the 14.7 are read from it.

## Computed checks

Method 1: linearity of expectation with geometric waits, exact fractions.
Method 2: the exact distribution of the collection time T by inclusion-exclusion, P(T <= m) = sum_i (-1)^i C(6, i)
((6 - i)/6)^m, and E[T] = sum_{m >= 0} P(T > m), summed exactly far enough that the tail is below 1e-30; also a
Markov-chain first-step recursion.
Method 3: Monte Carlo with 400,000 independent collections (different seed), and the film's seeded run recomputed here.

```python
import math, random
from fractions import Fraction as F

n = 6
# method 1
means = [F(n, n - k) for k in range(n)]
assert [float(x) for x in means] == [1.0, 1.2, 1.5, 2.0, 3.0, 6.0]
E1 = sum(means)
assert E1 == F(147, 10) == n * sum(F(1, i) for i in range(1, n + 1))
assert sum(means[:4]) == F(57, 10) and means[-1] == 6

# method 2a: inclusion-exclusion distribution, E[T] = sum_m P(T > m)
def p_le(m):
    return sum(F((-1) ** i * math.comb(n, i) * (n - i) ** m, n ** m) for i in range(n + 1))
E2 = sum(1 - p_le(m) for m in range(0, 700))
assert abs(float(E2) - 14.7) < 1e-12, float(E2)
assert p_le(5) == 0 and p_le(6) == F(math.factorial(6), 6 ** 6)
assert f"{float(p_le(6)) * 100:.1f}%" == "1.5%"

# method 2b: first-step recursion on the number found, e[k] = 1 + (k/n) e[k] + ((n-k)/n) e[k+1]
e = {n: F(0)}
for k in range(n - 1, -1, -1):
    e[k] = (1 + F(n - k, n) * e[k + 1]) / (1 - F(k, n))
assert e[0] == F(147, 10)

# method 3a: Monte Carlo, independent seed
rng = random.Random(2027)
tot, last = 0, 0
for _ in range(400_000):
    seen, c, c_last = set(), 0, 0
    while len(seen) < n:
        c += 1
        x = rng.randrange(n)
        if len(seen) == n - 1:
            c_last += 1
        seen.add(x)
    tot += c
    last += c_last
assert abs(tot / 400_000 - 14.7) < 0.05, tot / 400_000
assert abs(last / 400_000 - 6.0) < 0.05, last / 400_000

# method 3b: the film's run, recomputed without the model file
r = random.Random(365)
d = []
while len(set(d)) < n:
    d.append(r.randrange(n))
assert d == [5, 2, 5, 1, 2, 4, 1, 4, 3, 4, 3, 5, 4, 1, 0] and len(d) == 15
w, c, seen = [], 0, set()
for x in d:
    c += 1
    if x not in seen:
        seen.add(x); w.append(c); c = 0
assert w == [1, 1, 2, 2, 3, 6] and sum(w) == 15
assert len(d) - n == 9                      # doubles
# seed disclosure: 365 is the first seed with 15 capsules and waits 1, 1, 2, 2, 3, 6
def waits(seed):
    r = random.Random(seed); dd = []
    while len(set(dd)) < n:
        dd.append(r.randrange(n))
    ww, cc, ss = [], 0, set()
    for x in dd:
        cc += 1
        if x not in ss:
            ss.add(x); ww.append(cc); cc = 0
    return ww
assert next(s for s in range(1, 20000) if waits(s) == [1, 1, 2, 2, 3, 6]) == 365
assert f"{float(10 * sum(F(1, i) for i in range(1, 11))):.1f}" == "29.3"
print("all checks pass", float(E1))
```

## Sources

- E. W. Weisstein, "Coupon Collector's Problem", MathWorld: https://mathworld.wolfram.com/CouponCollectorsProblem.html
  ("the expectation value of the collection time is nH_n, where H_n is a harmonic number", for equally likely
  coupons). Checked 2 Jan 2027.
- W. Feller, An Introduction to Probability Theory and Its Applications, Vol. 1 (3rd ed., 1968), chapter IX (waiting
  times for a full set of coupons; not quoted on screen).
- All numbers on screen were recomputed above with exact arithmetic; no statistic is taken from a source.
