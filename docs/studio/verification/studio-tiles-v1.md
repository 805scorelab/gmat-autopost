# Verification: studio-tiles-v1 (The Floor That Can't Be Tiled)

Pillar D, patterns and proofs without words. Claims on screen and in the narration:

1. An 8 x 8 floor of alternating blue and white tiles with two opposite corners cut out has 62 tiles: 30 blue, 32 white
   (both cut corners are blue).
2. A slab (domino) covers two neighbouring tiles, always one blue and one white; 31 slabs would need 31 of each, so
   31 slabs can never cover the cut floor. Every try leaves two tiles bare (the film shows two seeded tries; both
   leave two white tiles bare).
3. Cut one blue and one white tile anywhere instead: 31 slabs always fit (Gomory's theorem). Reason shown: one closed
   loop runs through all 64 tiles with colours alternating; two cuts of opposite colours split it into two pieces of
   even length, which pair off into slabs along the loop. The film's cuts give pieces of 22 + 40 and 28 + 34 tiles.
4. The full uncut floor has 12,988,816 slab tilings (used only as a control for method B, not on screen).

## Computed checks

Method A: colour count, maximum bipartite matching (Kuhn) and the loop construction for all 32 x 32 opposite-colour
cuts. Method B (independent): transfer-matrix (broken-profile) count of all tilings of the floor with holes.

```python
from itertools import product

N = 8
col = lambda r, c: (r + c) % 2          # 0 blue, 1 white
cells = [(r, c) for r in range(N) for c in range(N)]
cut = {(0, 0), (7, 7)}
left = [x for x in cells if x not in cut]
assert col(0, 0) == col(7, 7) == 0
assert sum(col(*x) == 0 for x in left) == 30 and sum(col(*x) == 1 for x in left) == 32

def nb(x):
    r, c = x
    for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        if 0 <= r + dr < N and 0 <= c + dc < N:
            yield (r + dr, c + dc)

# every slab joins different colours
assert all(col(*a) != col(*b) for a in cells for b in nb(a))

def matching(free):
    free = set(free); m = {}
    def aug(b, seen):
        for w in nb(b):
            if w in free and w not in seen:
                seen.add(w)
                if w not in m or aug(m[w], seen):
                    m[w] = b; return True
        return False
    return sum(aug(b, set()) for b in sorted(x for x in free if col(*x) == 0))

# Method A: maximum matching of the cut floor is 30 < 31
assert matching(left) == 30

# Method B: transfer-matrix count of tilings with holes
def tilings(holes):
    from functools import lru_cache
    @lru_cache(None)
    def go(i, mask):                     # i = cell index, mask = cells i..i+N-1 already filled
        if i == N * N:
            return 1 if mask == 0 else 0
        r, c = divmod(i, N)
        if (r, c) in holes:
            return go(i + 1, mask >> 1) if not mask & 1 else 0
        if mask & 1:
            return go(i + 1, mask >> 1)
        tot = 0
        if c + 1 < N and not mask & 2 and (r, c + 1) not in holes:
            tot += go(i + 2, mask >> 2)
        if r + 1 < N and (r + 1, c) not in holes:
            tot += go(i + 1, (mask >> 1) | (1 << (N - 1)))
        return tot
    return go(0, 0)

assert tilings(frozenset()) == 12988816            # control: OEIS A004003, 8 x 8
assert tilings(frozenset(cut)) == 0                # the cut floor: no tiling at all

# the film's loop through all 64 tiles
P = [(0, c) for c in range(N)]
for r in range(1, N):
    P += [(r, c) for c in (range(N - 1, 0, -1) if r % 2 else range(1, N))]
P += [(r, 0) for r in range(N - 1, 0, -1)]
assert len(set(P)) == 64 and all(abs(a[0]-b[0]) + abs(a[1]-b[1]) == 1 for a, b in zip(P, P[1:] + P[:1]))
assert all(col(*P[k]) != col(*P[(k + 1) % 64]) for k in range(64))   # colours alternate along the loop

def gomory(b, w):
    i, j = sorted((P.index(b), P.index(w)))
    s1, s2 = P[i + 1:j], P[j + 1:] + P[:i]
    assert len(s1) % 2 == 0 and len(s2) % 2 == 0
    sl = [(s[k], s[k + 1]) for s in (s1, s2) for k in range(0, len(s), 2)]
    covered = [x for p in sl for x in p]
    assert len(sl) == 31 and len(set(covered)) == 62 and b not in covered and w not in covered
    assert all(a2 in set(nb(a1)) for a1, a2 in sl)
    return len(s1), len(s2)

blues = [x for x in cells if col(*x) == 0]; whites = [x for x in cells if col(*x) == 1]
n = 0
for b, w in product(blues, whites):
    gomory(b, w)                                    # method A: loop construction
    n += 1
assert n == 1024
# method B on a sample of 64 cuts (every blue with two whites) plus the film's cuts
for k, b in enumerate(blues):
    for w in (whites[k], whites[-1 - k]):
        assert tilings(frozenset({b, w})) > 0
assert gomory((2, 4), (5, 2)) == (22, 40)
assert gomory((5, 5), (1, 6)) == (28, 34)
for b, w in (((2, 4), (5, 2)), ((5, 5), (1, 6))):
    assert col(*b) == 0 and col(*w) == 1 and tilings(frozenset({b, w})) > 0
# two blue cuts or two white cuts: never tileable (sample)
assert tilings(frozenset({(0, 0), (2, 2)})) == 0 and tilings(frozenset({(0, 1), (3, 4)})) == 0
print("all checks pass")
```

The film's two tries (build/studio/tiles_model.py, seeds 11 and 29) are maximum matchings of 30 slabs leaving tiles
(0, 1), (0, 5) and (4, 3), (4, 7) bare, all white; the render asserts this.

## Sources

- Wikipedia, "Mutilated chessboard problem" (colouring argument: 32 squares of one colour and 30 of the other remain;
  Gomory's theorem with the Hamiltonian-cycle proof; origin Max Black, Critical Thinking, 1946; Gardner 1957):
  https://en.wikipedia.org/wiki/Mutilated_chessboard_problem (read 25 Dec 2026)
- Wolfram Demonstrations, "Gomory's Theorem": https://demonstrations.wolfram.com/GomorysTheorem/
- OEIS A004003, domino tilings of a 2n x 2n square (8 x 8: 12,988,816): https://oeis.org/A004003 (read 25 Dec 2026)
- R. Honsberger, Mathematical Gems I (MAA, 1973), credited source of Gomory's proof.
