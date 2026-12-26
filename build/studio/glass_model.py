"""Authoritative model for studio-glass-v1 (64 panes, 65 panes): the Fibonacci square-to-rectangle dissection.

Square of side c = a + b (a, b, c consecutive Fibonacci numbers) cut into two right triangles (legs c and a) and two
right trapezoids (parallel sides a and b, width b). The same four pieces rearrange into a b x (c + b) rectangle whose
"diagonal" is really a thin parallelogram: a gap of area +1 when c = 8 (64 -> 65), an overlap of area 1 when c = 13
(169 -> 168). Coordinates: math y-up, 1 unit = 1 pane. Every number on screen comes from here."""
import math
from fractions import Fraction as F


def square_pieces(a, b):
    """the four pieces in the square [0, c]^2 (counter-clockwise vertex order); keys fixed for colours"""
    c = a + b
    return {"A": [(0, 0), (c, 0), (c, a)],                   # ruby triangle (bottom right)
            "C": [(0, 0), (c, a), (0, a)],                   # cobalt triangle (bottom left)
            "D": [(0, a), (b, a), (a, c), (0, c)],           # amber trapezoid (top left)
            "B": [(b, a), (c, a), (c, c), (a, c)]}           # emerald trapezoid (top right)


def rect_pieces(a, b):
    """the target b x (c + b) rectangle, horizontal, before the vertical turn"""
    c = a + b
    return {"A": [(0, 0), (c, 0), (c, a)],
            "B": [(c, 0), (c + b, 0), (c + b, b), (c, a)],
            "C": [(c + b, b), (b, b), (b, b - a)],
            "D": [(0, 0), (b, b - a), (b, b), (0, b)]}


def rot(p, k):
    x, y = p
    for _ in range(k % 4):
        x, y = -y, x
    return (x, y)


def match(src, dst):
    """rotation k (quarter turns, CCW) and integer translation that carry polygon src onto dst exactly"""
    for k in range(4):
        r = [rot(p, k) for p in src]
        for p0 in dst:
            dx, dy = p0[0] - r[0][0], p0[1] - r[0][1]
            if sorted((x + dx, y + dy) for x, y in r) == sorted(dst):
                return k, (dx, dy)
    raise ValueError("no rigid match")


def vertical(p, b):
    """turn the horizontal rectangle a quarter turn CCW into [0, b] x [0, c + b]"""
    x, y = p
    return (b - y, x)


def area(poly):
    s = 0
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        s += F(x0) * y1 - F(x1) * y0
    return s / 2


def poses(a, b):
    """per piece: (quarter turns, translation) from square-local coordinates to the vertical rectangle"""
    sq, rc = square_pieces(a, b), rect_pieces(a, b)
    out = {}
    for k, poly in sq.items():
        q, (dx, dy) = match(poly, rc[k])
        # vertical(p) = rot(p, 1) + (b, 0)
        tx, ty = rot((dx, dy), 1)
        out[k] = (q + 1, (tx + b, ty))
    return out


def apply(p, pose):
    q, (tx, ty) = pose
    x, y = rot(p, q)
    return (x + tx, y + ty)


def slit(a, b):
    """the parallelogram between the two staircases of the vertical rectangle: (corner, u, v), signed area det(u, v)"""
    c = a + b
    P = [(0, 0), (b, b - a), (c + b, b), (c, a)]
    Q = [vertical(p, b) for p in P]
    u = (Q[1][0] - Q[0][0], Q[1][1] - Q[0][1])
    v = (Q[3][0] - Q[0][0], Q[3][1] - Q[0][1])
    return Q, u, v


def det(u, v):
    return u[0] * v[1] - u[1] * v[0]


def euclid_chain(u, v):
    """shears (which, multiple) that take the slit's spanning vectors to a unit square, area constant at every step"""
    steps = []
    u, v = tuple(u), tuple(v)
    while not (sorted(map(abs, u + v)) == [0, 0, 1, 1] and abs(det(u, v)) == 1 and 0 in u and 0 in v):
        nu, nv = math.hypot(*u), math.hypot(*v)
        if nv >= nu:
            nv_ = (v[0] - u[0], v[1] - u[1])
            steps.append(("v", u, v, nv_))
            v = nv_
        else:
            nu_ = (u[0] - v[0], u[1] - v[1])
            steps.append(("u", u, v, nu_))
            u = nu_
        assert len(steps) < 20
    return steps, u, v


def cassini(a, b):
    c = a + b
    return b * (c + b) - c * c


if __name__ == "__main__":
    for a, b in ((3, 5), (5, 8)):
        c = a + b
        print(c, "x", c, "=", c * c, "->", b, "x", c + b, "=", b * (c + b), "gap/overlap", cassini(a, b))
        print(poses(a, b))
        Q, u, v = slit(a, b)
        print("slit", Q, u, v, det(u, v))
        print(euclid_chain(u, v)[0])
