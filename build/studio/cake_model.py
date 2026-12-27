"""One authoritative model for studio-cake-v1 (Moser's circle problem on a birthday cake).

n candles stand on the rim of a round cake; one straight cut joins every pair of candles. If no three cuts meet at one
point, the cake falls into 1 + C(n, 2) + C(n, 4) pieces: 1, 2, 4, 8, 16, 31, 57, 99, 163, 256.
Why (acted out in the film): a cut that crosses k earlier cuts adds k + 1 pieces (one each time the knife reaches an
earlier cut, one when it reaches the far rim). So pieces = 1 + (number of cuts) + (number of crossings), and every
crossing belongs to exactly one set of 4 candles (the two cuts that cross are the diagonals of that quadrilateral).

Coordinates: unit circle, angles in degrees, counter-clockwise, y up.
"""
import math
from itertools import combinations

import cv2
import numpy as np

# candle angles: irregular on purpose (a regular hexagon has three cuts through the centre: only 30 pieces).
# Chosen by search_angles() for the largest smallest piece and a clear margin against three cuts meeting.
ANG6 = [95.0, 291.0, 202.0, 335.0, 154.0, 40.0]       # in order of arrival
ANG10_EXTRA = [313.3, 219.6, 64.8, 120.7]          # four more candles for the finale (10 candles, 256 pieces)


def pt(a):
    r = math.radians(a)
    return (math.cos(r), math.sin(r))


def moser(n):
    return 1 + math.comb(n, 2) + math.comb(n, 4)


def cut_order(n):
    """candle k (k = 1..n-1) cuts to every earlier candle j = 0..k-1, in that order"""
    return [(j, k) for k in range(1, n) for j in range(k)]


def seg_cross(p, q, r, s):
    """parameter u along p->q where it crosses r->s strictly inside both, else None"""
    d = (q[0] - p[0]) * (s[1] - r[1]) - (q[1] - p[1]) * (s[0] - r[0])
    if abs(d) < 1e-12:
        return None
    u = ((r[0] - p[0]) * (s[1] - r[1]) - (r[1] - p[1]) * (s[0] - r[0])) / d
    v = ((r[0] - p[0]) * (q[1] - p[1]) - (r[1] - p[1]) * (q[0] - p[0])) / d
    if 1e-9 < u < 1 - 1e-9 and 1e-9 < v < 1 - 1e-9:
        return u
    return None


def cut_events(angles):
    """for every cut in cut order: (j, k, P, Q, [u of each crossing with an earlier cut, sorted])
    the knife runs from candle k (newest) to candle j"""
    P = [pt(a) for a in angles]
    out = []
    done = []
    for j, k in cut_order(len(angles)):
        p, q = P[k], P[j]
        us = sorted(u for (r, s) in done if (u := seg_cross(p, q, r, s)) is not None)
        out.append((j, k, p, q, us))
        done.append((p, q))
    return out


def crossings(angles):
    P = [pt(a) for a in angles]
    segs = [(P[j], P[k]) for j, k in combinations(range(len(P)), 2)]
    X = []
    for (a, b), (c, d) in combinations(segs, 2):
        u = seg_cross(a, b, c, d)
        if u is not None:
            X.append((a[0] + u * (b[0] - a[0]), a[1] + u * (b[1] - a[1])))
    return X


def concurrency_margin(angles):
    """smallest distance from a crossing point to any third cut (unit radius); 0 means three cuts meet"""
    P = [pt(a) for a in angles]
    segs = [(P[j], P[k]) for j, k in combinations(range(len(P)), 2)]
    best = 9.0
    for i1, i2 in combinations(range(len(segs)), 2):
        (a, b), (c, d) = segs[i1], segs[i2]
        u = seg_cross(a, b, c, d)
        if u is None:
            continue
        x = (a[0] + u * (b[0] - a[0]), a[1] + u * (b[1] - a[1]))
        for i3, (e, f) in enumerate(segs):
            if i3 in (i1, i2):
                continue
            ex, ey = f[0] - e[0], f[1] - e[1]
            L = math.hypot(ex, ey)
            tt = max(0.0, min(1.0, ((x[0] - e[0]) * ex + (x[1] - e[1]) * ey) / L ** 2))
            best = min(best, math.hypot(x[0] - e[0] - tt * ex, x[1] - e[1] - tt * ey))
    return best


def raster_labels(angles, R=400, w=2, upto=None, min_px=12):
    """connected components of the disc minus the cuts (first `upto` cuts in cut order). Returns (count, labels)"""
    S = 2 * R + 8
    m = np.zeros((S, S), np.uint8)
    cv2.circle(m, (S // 2, S // 2), R, 255, -1, lineType=cv2.LINE_8)
    ev = cut_events(angles)
    if upto is not None:
        ev = ev[:upto]
    for j, k, p, q, us in ev:
        a = (int(round(S / 2 + p[0] * (R + 3))), int(round(S / 2 - p[1] * (R + 3))))
        b = (int(round(S / 2 + q[0] * (R + 3))), int(round(S / 2 - q[1] * (R + 3))))
        cv2.line(m, a, b, 0, w, lineType=cv2.LINE_8)
    n, lab = cv2.connectedComponents(m, connectivity=4)
    area = np.bincount(lab.ravel(), minlength=n)
    keep = np.zeros(n, np.int32)
    big = [i for i in range(1, n) if area[i] >= min_px]       # rasterisation slivers at a shared candle are not pieces
    for new, i in enumerate(big, 1):
        keep[i] = new
    return len(big), keep[lab]


def piece_areas(angles, R=400):
    n, lab = raster_labels(angles, R)
    areas = np.bincount(lab.ravel())[1:]
    return n, areas / (math.pi * R * R)


def search_angles(n=6, tries=1500, seed=805):
    rng = np.random.default_rng(seed)
    best = None
    for _ in range(tries):
        a = sorted(rng.uniform(0, 360, n))
        gaps = np.diff(a + [a[0] + 360])
        if gaps.min() < 30:
            continue
        mg = concurrency_margin(a)
        if mg < .05:
            continue
        cnt, ar = piece_areas(a, 400)
        if cnt != moser(n):
            continue
        sc = ar.min()
        if best is None or sc > best[0]:
            best = (sc, mg, [round(x) for x in a])
    return best


if __name__ == "__main__":
    import sys
    if "search" in sys.argv:
        print(search_angles())
        sys.exit()
    for nn in range(1, 7):
        a = ANG6[:nn]
        ev = cut_events(a)
        print(nn, moser(nn), 1 + len(ev) + sum(len(e[4]) for e in ev), raster_labels(a)[0])
    print("margin6", concurrency_margin(ANG6))
    n6, ar = piece_areas(ANG6)
    print("smallest piece (share of cake)", ar.min(), "largest", ar.max())
    A10 = ANG6 + ANG10_EXTRA
    print("10:", moser(10), raster_labels(A10, 900, 2)[0], "margin10", concurrency_margin(A10))
