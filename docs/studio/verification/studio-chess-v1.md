# Verification: studio-chess-v1 (How many squares on a chessboard?)

Claims on screen and in the narration:
1. An 8 x 8 chessboard holds squares of every size 1 x 1 to 8 x 8 made of its own cells.
2. A k x k square fits in (9 - k)^2 places: 64 (1 x 1), 49 (2 x 2), 36 (3 x 3), 25, 16, 9, 4, 1 (the whole board).
3. Running total while counting: 64, 113, 149, 174, 190, 199, 203, 204. In all: 204 squares.
4. The centres of all k x k squares form a (9 - k) x (9 - k) lattice of pitch one cell, centred on the board (the gold
   dot for each square sits on its centre).
5. Putting one block on every centre, the k x k lattice at level k, gives a stepped pyramid of 8 layers
   (8 x 8, 7 x 7, ..., 1 x 1 blocks) with 204 blocks: 1^2 + 2^2 + ... + 8^2 = 8 x 9 x 17 / 6 = 204.
6. The pyramid is solid: every block above level 1 rests fully on four blocks of the level below (or the board).

Model: build/studio/chess_model.py. Every dot, counter and block in the film comes from `chess_model.Count` events
(one event per square, in raster order) and `chess_model.centre`; the HUD counts are checked every frame against the
model (qc.json display checks).

## Computed checks

Method 1: brute force: enumerate every axis-aligned square of grid cells on the board by its corners (any pair of
grid-line coordinates with equal width and height), no formula.
Method 2: the closed form n(n + 1)(2n + 1)/6 and the per-size count (9 - k)^2, with exact integers; and a third check
that the pyramid built from the film's own model has 204 blocks, every one supported.

```python
import itertools, sys, pathlib
from fractions import Fraction

# Method 1: brute force over grid lines 0..8
lines = range(9)
sq = [(x0, y0, x1, y1) for x0, x1 in itertools.combinations(lines, 2) for y0, y1 in itertools.combinations(lines, 2)
      if x1 - x0 == y1 - y0]
assert len(sq) == 204
by_size = {k: sum(1 for s in sq if s[2] - s[0] == k) for k in range(1, 9)}
assert by_size == {1: 64, 2: 49, 3: 36, 4: 25, 5: 16, 6: 9, 7: 4, 8: 1}

# Method 2: formulas
assert all(by_size[k] == (9 - k) ** 2 for k in range(1, 9))
n = 8
assert n * (n + 1) * (2 * n + 1) // 6 == 204 and Fraction(8 * 9 * 17, 6) == 204
assert sum(k * k for k in range(1, 9)) == 204
run, acc = [], 0
for k in range(1, 9):
    acc += (9 - k) ** 2
    run.append(acc)
assert run == [64, 113, 149, 174, 190, 199, 203, 204]

# the film's model gives the same counts, centres and pyramid
sys.path.insert(0, str(pathlib.Path("build/studio").resolve()))
import chess_model as C
assert C.TOTAL == 204 and C.RUNNING == run
assert [C.count(k) for k in C.SIZES] == [by_size[k] for k in range(1, 9)]
for k in C.SIZES:
    cs = sorted(set(C.centre(k, r, c) for r, c in C.squares(k)))
    m = 9 - k
    assert len(cs) == m * m                                      # one centre per square, no two squares share one
    xs = sorted(set(x for x, _ in cs))
    assert xs == [-(m - 1) / 2 + i for i in range(m)]           # pitch 1, centred on the board
# the centre of each brute-force square equals the model's centre
cen1 = sorted(((x0 + x1) / 2 - 4, (y0 + y1) / 2 - 4, x1 - x0) for x0, y0, x1, y1 in sq)
cen2 = sorted((C.centre(k, r, c)[0], C.centre(k, r, c)[1], k) for k in C.SIZES for r, c in C.squares(k))
assert cen1 == cen2
# pyramid: block for each square at level k; every block above level 1 sits on 4 blocks of level k - 1
blocks = {(x, y, k) for x, y, k in cen2}
assert len(blocks) == 204
for x, y, k in blocks:
    if k > 1:
        for dx in (-.5, .5):
            for dy in (-.5, .5):
                assert (x + dx, y + dy, k - 1) in blocks
# the schedule used by the film finds every square exactly once and ends at 204
ct = C.Count({k: k for k in C.SIZES}, {k: .5 for k in C.SIZES})
assert len(ct.events) == 204 and ct.found(100) == 204
assert [ct.found(k + .5 + 1e-9) for k in C.SIZES] == run
print("all checks pass")
```

## Sources
- Plus Magazine (University of Cambridge, Millennium Mathematics Project), puzzle page 45, "How many squares on a
  chessboard?": n^2 squares of side 8 - (n - 1), 1 + 4 + 9 + ... + 64 = 204. https://plus.maths.org/content/puzzle-page-45
- 204 (number), square pyramidal number: "204 balls may be stacked in a pyramid whose base is an 8 x 8 square",
  1^2 + 2^2 + ... + 8^2 = 204. https://en.wikipedia.org/wiki/204_(number)
- Sum of squares formula n(n + 1)(2n + 1)/6 (square pyramidal numbers, OEIS A000330). https://oeis.org/A000330
