"""One authoritative model for studio-chess-v1: every square on an 8 x 8 chessboard.

A k x k square (k = 1..8) of the board's own cells is fixed by its top-left cell (r, c) with 0 <= r, c <= 8 - k,
so there are (9 - k)^2 of them. Its centre, in cell units from the board centre, is (c + k/2 - 4, r + k/2 - 4).
The centres of all k x k squares form a (9 - k) x (9 - k) lattice with pitch 1, centred on the board. Raising lattice
k to level k (a unit block from height k - 1 to k) stacks the eight lattices into a stepped pyramid of 204 blocks.
"""
N = 8
SIZES = list(range(1, N + 1))


def count(k):
    return (N + 1 - k) ** 2


def squares(k):
    """[(r, c)] top-left cells of every k x k square, in raster order (row by row)"""
    return [(r, c) for r in range(N + 1 - k) for c in range(N + 1 - k)]


def centre(k, r, c):
    return (c + k / 2 - N / 2, r + k / 2 - N / 2)


TOTAL = sum(count(k) for k in SIZES)              # 204
RUNNING = [sum(count(j) for j in SIZES[:i + 1]) for i in range(N)]   # 64, 113, 149, 174, 190, 199, 203, 204


class Count:
    """the counting schedule: size k's squares are found one by one in raster order between t0[k] and t0[k] + dur[k]"""

    def __init__(self, t0, dur):
        self.t0, self.dur = dict(t0), dict(dur)
        self.events = []                            # (time, k, r, c)
        for k in SIZES:
            sq = squares(k)
            n = len(sq)
            for i, (r, c) in enumerate(sq):
                te = self.t0[k] + (self.dur[k] * i / (n - 1) if n > 1 else 0.0)
                self.events.append((te, k, r, c))
        self.events.sort()

    def found(self, t):
        return sum(1 for te, *_ in self.events if te <= t)

    def found_k(self, k, t):
        return sum(1 for te, kk, *_ in self.events if kk == k and te <= t)

    def size_now(self, t):
        """the size being counted (0 before the count starts)"""
        cur = 0
        for k in SIZES:
            if t >= self.t0[k]:
                cur = k
        return cur

    def frame_pos(self, k, t):
        """continuous (r, c) of the sweeping k x k frame: it glides from one square to the next"""
        sq = squares(k)
        n = len(sq)
        if n == 1:
            return sq[0]
        u = (t - self.t0[k]) / self.dur[k] * (n - 1)
        u = max(0.0, min(n - 1.0, u))
        i = int(u)
        if i >= n - 1:
            return sq[-1]
        f = u - i
        f = f * f * (3 - 2 * f)
        (r0, c0), (r1, c1) = sq[i], sq[i + 1]
        if r1 != r0:                              # a new row: the frame jumps back (drawn as a quick slide)
            return (r0 + (r1 - r0) * f, c0 + (c1 - c0) * f)
        return (r0, c0 + (c1 - c0) * f)
