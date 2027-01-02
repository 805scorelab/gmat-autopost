"""One authoritative model for studio-chase-v1 (four skaters chasing each other on a square rink: the mice problem).

World metres, the rink centre at the origin, y up. N = 4 skaters start at the corners of a square of side S = 10 m,
skater k at angle 225 + 90 k degrees (k = 0 bottom left, 1 bottom right, 2 top right, 3 top left), and each skates at
the same constant speed straight at the next one (k chases k + 1, anticlockwise). By symmetry they always form a
square, which shrinks and turns. Each moves along her side of the square, at right angles to the side her chaser
runs along, so her motion never changes her chaser's gap: every gap shrinks at the full speed v.
    gap(s) = S - s          where s = distance skated so far (0 <= s <= S)
    r(s)   = gap / sqrt(2)  (distance to the centre)
    angle  = angle0 + ln(r0 / r)   (radians, anticlockwise; a logarithmic spiral, 45 degrees to the radius)
So each skater meets the others at the centre after skating exactly S = 10 m, while the angle grows without bound
(infinitely many turns). Curvature along the path: kappa(s) = 1 / (S - s).
General regular n-gon: each skates S / (1 - cos(2 pi / n)); n = 4 gives S.
"""
import math

import numpy as np

S = 10.0
N = 4
R0 = S / math.sqrt(2)


def angle0(k):
    return math.radians(225 + 90 * k)


def pos(k, s):
    """skater k after skating s metres"""
    s = min(max(s, 0.0), S)
    gap = S - s
    if gap <= 1e-12:
        return (0.0, 0.0)
    r = gap / math.sqrt(2)
    a = angle0(k) + math.log(R0 / r)
    return (r * math.cos(a), r * math.sin(a))


def gap(s):
    return S - min(max(s, 0.0), S)


def heading(k, s):
    """unit direction of motion (toward the next skater)"""
    p, q = pos(k, s), pos((k + 1) % N, s)
    d = math.dist(p, q) or 1.0
    return ((q[0] - p[0]) / d, (q[1] - p[1]) / d)


def turns(s):
    gp = gap(s)
    if gp <= 0:
        return math.inf
    return math.log(R0 / (gp / math.sqrt(2))) / (2 * math.pi)


def path(k, s1, s0=0.0, n=None):
    """points of skater k's trail from s0 to s1, dense near the centre (uniform in log gap)"""
    s1 = min(s1, S - 1e-9)
    if s1 <= s0:
        return [pos(k, s0)]
    g0, g1 = gap(s0), gap(s1)
    n = n or max(8, int(60 + 80 * math.log(g0 / g1)))
    gs = np.exp(np.linspace(math.log(g0), math.log(g1), n))
    return [pos(k, S - g) for g in gs]


def uncurl(k, lam, s1=S - 1e-6, n=900):
    """skater k's full trail with its curvature scaled by (1 - lam): lam = 0 is the spiral, lam = 1 the straight side
    from her corner to the next corner. Arc length stays s1 at every lam (it is parametrised by arc length)."""
    p0 = pos(k, 0.0)
    h0 = heading(k, 0.0)
    psi0 = math.atan2(h0[1], h0[0])
    # sample arc length densely near the end; psi(s) = psi0 + (1 - lam) * ln(S / (S - s)) (anticlockwise turning)
    g = np.exp(np.linspace(math.log(S), math.log(S - s1), n))
    s = S - g
    psi = psi0 + (1 - lam) * np.log(S / (S - s))
    ds = np.diff(s)
    mid = (psi[1:] + psi[:-1]) / 2
    x = p0[0] + np.concatenate([[0], np.cumsum(np.cos(mid) * ds)])
    y = p0[1] + np.concatenate([[0], np.cumsum(np.sin(mid) * ds)])
    return np.stack([x, y], 1)


def length_general(n, side=S):
    return side / (1 - math.cos(2 * math.pi / n))
