"""One authoritative model for studio-snap-v1 (the broken breadstick): break a stick of length 1 at two independent
uniform points; the three pieces make a triangle iff every piece is shorter than 1/2. Probability exactly 1/4.

Viviani map: in an equilateral triangle of height 1, a point's three distances to the sides add up to 1. A snap with
pieces (a, b, c) (left, middle, right) is the point P = a*VA + b*VB + c*VC: distance a to the bottom side (opposite
the top vertex A), b to the right side (opposite B, bottom left), c to the left side (opposite C, bottom right).
Triangle iff P lies in the medial triangle (all three distances < 1/2), which is 1/4 of the area: the three corner
triangles are congruent to it."""
import math
import numpy as np

S3 = math.sqrt(3.0)
SIDE = 2 / S3                                    # side of the equilateral triangle of height 1
VA, VB, VC = np.array([0.0, 1.0]), np.array([-SIDE / 2, 0.0]), np.array([SIDE / 2, 0.0])   # y up, centred at x = 0
N_FLOOD = 9995                                   # plus the 5 opening trials = 10,000 snaps
SEED = 805


def pieces(u, v):
    lo, hi = min(u, v), max(u, v)
    return lo, hi - lo, 1 - hi


def is_triangle(a, b, c):
    return max(a, b, c) < 0.5


def point(a, b, c):
    return a * VA + b * VB + c * VC


def feet(a, b, c):
    """feet of the perpendiculars from P onto the bottom side, the right side (B..C? no: C..A) and the left side (A..B),
    in the order of the pieces (a -> bottom, b -> right side CA, c -> left side AB)"""
    P = point(a, b, c)
    out = []
    for p0, p1 in ((VB, VC), (VC, VA), (VA, VB)):
        d = p1 - p0
        k = np.dot(P - p0, d) / np.dot(d, d)
        out.append(p0 + k * d)
    return P, out


def snaps(n=N_FLOOD, seed=SEED):
    rng = np.random.default_rng(seed)
    uv = rng.random((n, 2))
    lo, hi = uv.min(1), uv.max(1)
    a, b, c = lo, hi - lo, 1 - hi
    ok = np.maximum(np.maximum(a, b), c) < 0.5
    P = a[:, None] * VA + b[:, None] * VB + c[:, None] * VC
    return a, b, c, ok, P


# the opening trials on the breadboard (break points chosen to show a clear yes, a clear no, a yes)
TRIALS = [(0.30, 0.66), (0.42, 0.78), (0.14, 0.33), (0.11, 0.86), (0.37, 0.58)]
TRIAL_OK = [is_triangle(*pieces(u, v)) for u, v in TRIALS]
assert TRIAL_OK == [True, True, False, False, True]


def fold_point(p, corner):
    """reflect point p across the medial line opposite `corner` (0 = A, 1 = B, 2 = C): the corner triangle folds onto
    the middle one"""
    V = (VA, VB, VC)
    m = [(V[(corner + 1) % 3] + V[corner]) / 2, (V[(corner + 2) % 3] + V[corner]) / 2]
    d = m[1] - m[0]
    d = d / np.linalg.norm(d)
    q = np.asarray(p) - m[0]
    return m[0] + 2 * np.dot(q, d) * d - q


def fold_points(P, corner, k):
    """points of a corner triangle part-way through the fold (k 0..1): rotation about the hinge seen from above,
    i.e. the component across the hinge is scaled by cos(pi k)"""
    V = (VA, VB, VC)
    m0 = (V[(corner + 1) % 3] + V[corner]) / 2
    m1 = (V[(corner + 2) % 3] + V[corner]) / 2
    d = (m1 - m0) / np.linalg.norm(m1 - m0)
    nrm = np.array([-d[1], d[0]])
    q = P - m0
    along = q @ d
    across = q @ nrm
    return m0 + along[:, None] * d + (across * math.cos(math.pi * k))[:, None] * nrm


def region(P):
    """0 = middle (triangle), 1/2/3 = corner A/B/C (that piece is over half)"""
    a = P[..., 1]
    # recover barycentric weights
    c = (P[..., 0] - (VB[0] * (1 - a))) / SIDE           # x = -SIDE/2 * b + SIDE/2 * c, with b + c = 1 - a
    b = 1 - a - c
    r = np.zeros(a.shape, int)
    r[a >= .5] = 1
    r[b >= .5] = 2
    r[c >= .5] = 3
    return r
