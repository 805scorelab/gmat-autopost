"""Authoritative model for studio-frost-v1 (the Koch snowflake on a frosted window). Units: the first triangle has
side 1 and area 1 ("1 triangle"). Every number, count and shape in the film comes from here."""
from fractions import Fraction as F
import math

import numpy as np

STEPS = 5


def edges(n):
    return 3 * 4 ** n


def perimeter(n):            # in sides of the first triangle
    return F(3) * F(4, 3) ** n


def added_area(k):           # area added at step k (k >= 1), in triangles: 3 * 4^(k-1) spikes of (1/9)^k each
    return F(3 * 4 ** (k - 1), 9 ** k)


def area(n):
    return 1 + sum(added_area(k) for k in range(1, n + 1))


AREA_LIMIT = F(8, 5)
CIRCLE_RATIO = 4 * math.pi / (3 * math.sqrt(3))      # circumscribed circle / triangle = 2.418


def base_triangle(cx, cy, R):
    """vertices clockwise on screen (y down), apex up"""
    return [(cx + R * math.cos(a), cy - R * math.sin(a)) for a in (math.pi / 2, math.pi / 2 - 2 * math.pi / 3,
                                                                    math.pi / 2 - 4 * math.pi / 3)]


def subdivide(pts, k=1.0):
    """one Koch step on a closed clockwise polygon (screen coordinates); k scales the spike height (0..1)"""
    out = []
    n = len(pts)
    for i in range(n):
        a = np.array(pts[i], float)
        b = np.array(pts[(i + 1) % n], float)
        d = b - a
        nrm = np.array((d[1], -d[0]))            # outward for a clockwise polygon on a y-down screen
        p1, p3 = a + d / 3, a + 2 * d / 3
        peak = a + d / 2 + nrm / np.linalg.norm(nrm) * np.linalg.norm(d) / 3 * math.sqrt(3) / 2 * k
        out += [tuple(a), tuple(p1), tuple(peak), tuple(p3)]
    return out


def levels(cx, cy, R, n=STEPS):
    L = [base_triangle(cx, cy, R)]
    for _ in range(n):
        L.append(subdivide(L[-1]))
    return L


def spikes(cx, cy, R, k):
    """the triangles added at step k: [(base point a, peak, base point b)]"""
    prev = levels(cx, cy, R, k - 1)[-1]
    nxt = subdivide(prev)
    return [(nxt[4 * i + 1], nxt[4 * i + 2], nxt[4 * i + 3]) for i in range(len(prev))]


def poly_area(pts):
    p = np.asarray(pts, float)
    return 0.5 * abs(np.dot(p[:, 0], np.roll(p[:, 1], -1)) - np.dot(p[:, 1], np.roll(p[:, 0], -1)))


if __name__ == "__main__":
    R = 1 / math.sqrt(3)
    L = levels(0, 0, R)
    A0 = poly_area(L[0])
    for n, P in enumerate(L):
        assert len(P) == edges(n)
        per = sum(math.dist(P[i], P[(i + 1) % len(P)]) for i in range(len(P)))
        assert abs(per - float(perimeter(n))) < 1e-9
        assert abs(poly_area(P) / A0 - float(area(n))) < 1e-9
        assert max(math.hypot(*p) for p in P) <= R + 1e-12
        print(n, edges(n), float(perimeter(n)), float(area(n)))
    print("ok")
