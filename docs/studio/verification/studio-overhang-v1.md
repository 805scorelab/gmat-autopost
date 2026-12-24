# Verification record: studio-overhang-v1 (The Leaning Stack)

Claims on screen and in the narration:
1. One block alone balances with at most 1/2 of its length past the edge (its centre of mass on the edge); pushed
   further, its centre of mass passes the edge and it tips.
2. Building from the top, each new block k goes under the stack with its right end below the stack's centre of mass,
   then the whole stack moves out by 1/(2k): steps 1/2, 1/4, 1/6, 1/8 ("Steps of one half, one quarter, one sixth,
   and one eighth.").
3. Overhang of the top block: 1/2, 3/4, 11/12, 25/24 for 1, 2, 3, 4 blocks; 25/24 > 1, and the top block's inner end
   is 1/24 past the edge ("Past one whole block. It clears the table.").
4. Overhang of n blocks = (1 + 1/2 + ... + 1/n) / 2 = H_n / 2 (the steps laid end to end); the HUD truncates to three
   decimals (so 226 blocks reads 2.999, never 3.000): 1.041 (4), 2.013 (31), 3.002 (227), 3.343 (450, the last count
   shown under the CTA).
5. The least n with overhang at least 2 is 31; at least 3 is 227 ("thirty-one blocks reach two, two hundred
   twenty-seven reach three"). The sum grows without bound (the harmonic series diverges).
Assumptions (on screen and in the caption): identical uniform rigid blocks of length 1, one block per level, each
stack balanced exactly at the limit (in practice you stay a hair inside it). Under the one-block-per-level restriction
the harmonic stack is optimal (Paterson and Zwick); with several blocks per level more overhang is possible, which
the film does not claim otherwise.

## Computed checks

Method 1, exact rational arithmetic on the closed form; method 2, an independent physical check: place the blocks at
the film's positions and verify with torque balance (centre of mass of every sub-stack over its support's edge),
then search for the block counts by direct accumulation.

```python
from fractions import Fraction as F
H = lambda n: sum(F(1, i) for i in range(1, n + 1))
ov = [H(n) / 2 for n in range(1, 5)]
assert ov == [F(1, 2), F(3, 4), F(11, 12), F(25, 24)]
assert ov[3] - 1 == F(1, 24) and ov[3] > 1
steps = [F(1, 2 * k) for k in (1, 2, 3, 4)]
assert steps == [F(1, 2), F(1, 4), F(1, 6), F(1, 8)] and sum(steps) == F(25, 24)
assert min(n for n in range(1, 400) if H(n) >= 4) == 31
assert min(n for n in range(1, 400) if H(n) >= 6) == 227
assert H(30) < 4 <= H(31) and H(226) < 6 <= H(227)
import math
trunc = lambda q: f"{math.floor(q * 1000) / 1000:.3f}"          # exact truncation of the Fraction
for n, s in ((4, "1.041"), (31, "2.013"), (226, "2.999"), (227, "3.002"), (450, "3.343")):
    assert trunc(H(n) / 2) == s, (n, float(H(n) / 2))
# divergence (Oresme): H(2^k) >= 1 + k/2, so the overhang passes any bound
for k in range(0, 16):
    assert H(2 ** k) >= 1 + F(k, 2)
print("method 1 ok")
```

```python
from fractions import Fraction as F
# method 2: physical placement and torque balance, built block by block as the film animates it
def build(n):
    xs = [F(0)]                                   # left ends, top block first; start: one block, right end at 1/2
    xs = [F(-1, 2)]
    for k in range(2, n + 1):
        com = sum(x + F(1, 2) for x in xs) / len(xs)
        assert com == 0                           # stack balanced on the table edge before the new block
        xs = xs + [com - 1]                       # new block under it, right end exactly below the centre of mass
        allcom = sum(x + F(1, 2) for x in xs) / len(xs)
        assert allcom == -F(1, 2 * k)             # whole stack's centre of mass is 1/(2k) inside the edge
        xs = [x - allcom for x in xs]             # slide out by 1/(2k)
    return xs
for n in range(1, 60):
    xs = build(n)
    for j in range(1, n):                         # every sub-stack's centre of mass sits on the right end of its support
        com = sum(x + F(1, 2) for x in xs[:j]) / j
        assert com == xs[j] + 1
    assert sum(x + F(1, 2) for x in xs) / n == 0
xs4 = build(4)
assert xs4[0] + 1 == F(25, 24) and xs4[0] == F(1, 24)
acc, n, hits = 0.0, 0, {}
while n < 300:
    n += 1
    acc += 1 / (2 * n)
    for target in (1, 2, 3):
        if acc >= target and target not in hits:
            hits[target] = n
assert hits == {1: 4, 2: 31, 3: 227}, hits
print("method 2 ok")
```

## Sources
- M. Paterson and U. Zwick, "Overhang", American Mathematical Monthly 116 (2009); arXiv:0710.2357,
  https://arxiv.org/abs/0710.2357 (block length 1; harmonic stacks give overhang H_n / 2 and are optimal when at most
  one block rests on another). Checked 24 Dec 2026 (UTC).
- E. W. Weisstein, "Book Stacking Problem", MathWorld, https://mathworld.wolfram.com/BookStackingProblem.html
  (d_n = H_n / 2; 4 books for 1 length, 31 for 2, 227 for 3). Checked 24 Dec 2026 (UTC).
