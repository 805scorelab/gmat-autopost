"""Authoritative model for studio-tiles-v1 (mutilated floor + Gomory's loop). Pure Python, no drawing.

Cell (r, c) on an 8 x 8 floor; colour (r + c) % 2: 0 = blue (cobalt), 1 = white (cream).
The two cut corners (0, 0) and (7, 7) are both blue, so 30 blue and 32 white tiles remain.
A slab covers two edge-adjacent cells, which always have different colours.
"""
N = 8
BLUE, WHITE = 0, 1
CORNERS = [(0, 0), (7, 7)]


def colour(rc):
    return (rc[0] + rc[1]) % 2


def nbrs(rc):
    r, c = rc
    for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        if 0 <= r + dr < N and 0 <= c + dc < N:
            yield (r + dr, c + dc)


def max_matching(cells, order_seed=0):
    """Kuhn's augmenting-path maximum matching on the cells (bipartite by colour); returns list of (blue, white)"""
    import random
    cells = set(cells)
    blues = sorted(x for x in cells if colour(x) == BLUE)
    rng = random.Random(order_seed)
    rng.shuffle(blues)
    match = {}                                  # white -> blue

    def aug(b, seen):
        nb = [w for w in nbrs(b) if w in cells]
        rng.shuffle(nb)
        for w in nb:
            if w in seen:
                continue
            seen.add(w)
            if w not in match or aug(match[w], seen):
                match[w] = b
                return True
        return False
    for b in blues:
        aug(b, set())
    return sorted((b, w) for w, b in match.items())


def loop():
    """one closed path through all 64 cells: row 0 left to right, rows 1-7 snake over columns 1-7, back up column 0"""
    path = [(0, c) for c in range(N)]
    for r in range(1, N):
        cols = range(N - 1, 0, -1) if r % 2 else range(1, N)
        path += [(r, c) for c in cols]
    path += [(r, 0) for r in range(N - 1, 0, -1)]
    assert len(path) == 64 and len(set(path)) == 64
    for a, b in zip(path, path[1:] + path[:1]):
        assert abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1
    return path


def gomory(cut_blue, cut_white):
    """cut the loop at the two removed cells; return the two strands and the slabs pairing consecutive cells"""
    P = loop()
    i, j = sorted((P.index(cut_blue), P.index(cut_white)))
    s1 = P[i + 1:j]
    s2 = P[j + 1:] + P[:i]
    assert len(s1) % 2 == 0 and len(s2) % 2 == 0
    slabs1 = [(s1[k], s1[k + 1]) for k in range(0, len(s1), 2)]
    slabs2 = [(s2[k], s2[k + 1]) for k in range(0, len(s2), 2)]
    return s1, s2, slabs1, slabs2


def floor_cells(removed):
    return [(r, c) for r in range(N) for c in range(N) if (r, c) not in removed]


# the film's two tries on the cut floor (seeded maximum matchings; both leave two white tiles bare)
TRY_SEEDS = (11, 29)
# the film's Gomory cuts: (blue, white)
CUTS = [((2, 4), (5, 2)), ((5, 5), (1, 6))]


def tries():
    out = []
    cells = floor_cells(CORNERS)
    for s in TRY_SEEDS:
        m = max_matching(cells, s)
        covered = {x for p in m for x in p}
        bare = sorted(set(cells) - covered)
        out.append((m, bare))
    return out


if __name__ == "__main__":
    cells = floor_cells(CORNERS)
    print("blue", sum(colour(x) == BLUE for x in cells), "white", sum(colour(x) == WHITE for x in cells))
    for m, bare in tries():
        print(len(m), bare, [colour(x) for x in bare])
    for b, w in CUTS:
        s1, s2, a, c = gomory(b, w)
        print(b, w, len(s1), len(s2), len(a) + len(c))
