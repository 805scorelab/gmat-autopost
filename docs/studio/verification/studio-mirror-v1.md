# Verification: studio-mirror-v1 (The Laser in the Mirror Box)

Pillar E, mathematics of the physical world (law of reflection). Claims on screen and in the narration:

1. A laser enters a 3 x 5 box with mirror walls at its bottom-left corner, at 45 degrees. It bounces 6 times and
   leaves through the top-right corner (B), the corner diagonally opposite. (Act 1 pauses the beam after 5 bounces
   with 11 of 15 squares crossed; the run is completed in the real box after the unfolding: 6 bounces, 15 of 15.)
2. On the way it crosses each of the box's 15 unit squares exactly once.
3. Why: each mirror shows a flipped copy of the box. Unfolding the 6 reflections turns the zigzag into one straight
   45-degree line through the copies. The line first meets a corner of the copies at 15, the least common multiple
   of 3 and 5: 15 / 3 = 5 copies across and 15 / 5 = 3 copies up. It crosses 5 - 1 = 4 vertical walls and 3 - 1 = 2
   horizontal walls: 4 + 2 = 6 bounces. Both 5 and 3 are odd, so the corner is the far one (right and top).
4. CTA example: a 3 x 4 box. lcm(3, 4) = 12: 4 copies across (even, so back to the left side), 3 up (odd, so the top):
   corner A, the top-left corner, after 3 + 2 = 5 bounces.

Assumption (stated in the caption; the film shows the idealised geometry): an ideal beam (a point ray, perfect mirrors, no loss); the corners are open, so the beam
leaves when it reaches one.

## Computed checks

Method A: the unfolding model (build/studio/mirror_model.py logic, restated). Method B (independent): a step-by-step
ray simulation in exact rational arithmetic that reflects the direction at each wall hit and stops at a corner.
Both methods are run for the film's two boxes and, as a control, every box up to 12 x 12.

```python
from fractions import Fraction as F
from math import gcd

def lcm(a, b):
    return a * b // gcd(a, b)

def fold(v, L):
    m = v % (2 * L)
    return m if m <= L else 2 * L - m

def fold_cell(i, L):
    m = i % (2 * L)
    return m if m < L else 2 * L - 1 - m

# Method A: unfolding
def unfold(a, b):
    n = lcm(a, b)
    walls = sorted([(a * k, "V") for k in range(1, n // a)] + [(b * k, "H") for k in range(1, n // b)])
    corner = (a if (n // a) % 2 else 0, b if (n // b) % 2 else 0)
    hits = [(fold(s, a), fold(s, b)) for s, _ in walls]
    cells = [(fold_cell(i, a), fold_cell(i, b)) for i in range(n)]
    return len(walls), corner, hits, cells, n

# Method B: exact ray tracing with reflections
def trace(a, b):
    x, y, dx, dy = F(0), F(0), 1, 1
    hits, cells = [], []
    while True:
        tx = (F(a) - x) if dx > 0 else x          # distance to the next vertical wall along x
        ty = (F(b) - y) if dy > 0 else y
        step = min(tx, ty)
        # unit cells crossed on this straight run (the ray passes through cell corners, one cell per unit)
        for k in range(int(step)):
            cx = int(x) + (k if dx > 0 else -k - 1)
            cy = int(y) + (k if dy > 0 else -k - 1)
            cells.append((cx, cy))
        x, y = x + dx * step, y + dy * step
        at_v, at_h = x in (0, a), y in (0, b)
        if at_v and at_h:
            return len(hits), (int(x), int(y)), hits, cells
        hits.append((int(x), int(y)))
        if at_v:
            dx = -dx
        if at_h:
            dy = -dy

for a, b in ((3, 5), (3, 4)):
    na, ca, ha, cla, n = unfold(a, b)
    nb, cb, hb, clb = trace(a, b)
    assert (na, ca, ha, cla) == (nb, cb, hb, clb), (a, b)

# the film's numbers
nb, corner, hits, cells = trace(3, 5)
assert lcm(3, 5) == 15 and 15 // 3 == 5 and 15 // 5 == 3
assert nb == 6 == (5 - 1) + (3 - 1)
assert corner == (3, 5)                                  # top-right: B
assert len(cells) == 15 and len(set(cells)) == 15        # every square once
assert hits == [(3, 3), (1, 5), (0, 4), (3, 1), (2, 0), (0, 2)]
nb2, corner2, _, cells2 = trace(3, 4)
assert lcm(3, 4) == 12 and nb2 == 5 == (4 - 1) + (3 - 1) and corner2 == (0, 4)   # top-left: A
assert len(set(cells2)) == 12

# control: both methods agree on every box up to 12 x 12; coprime sides visit every square exactly once
for a in range(1, 13):
    for b in range(1, 13):
        ua, ub = unfold(a, b), trace(a, b)
        assert ua[:4] == ub, (a, b)
        if gcd(a, b) == 1:
            assert len(set(ub[3])) == a * b == len(ub[3])
print("all checks pass")
```

## Sources

- Law of reflection (angle of incidence equals angle of reflection): E. Hecht, Optics, 5th ed., Pearson, 2017,
  section 4.4 "Reflection"; OpenStax University Physics Volume 3, section 1.2 "The Law of Reflection",
  https://openstax.org/books/university-physics-volume-3/pages/1-2-the-law-of-reflection
- Unfolding a billiard or light path in a rectangle into a straight line through reflected copies of the table:
  S. Tabachnikov, Geometry and Billiards, Student Mathematical Library vol. 30, American Mathematical Society, 2005,
  chapter 1 (the unfolding of billiard trajectories in a square and rectangle), https://bookstore.ams.org/stml-30
- The arithmetic (least common multiple, parity of the copy counts, bounce count n/a - 1 + n/b - 1) is computed above
  by two independent methods; no outside number is used.
