"""One authoritative model for studio-drill-v1: the Reuleaux triangle of width w (studio units: w = 1).

Body frame (y up): centroid at the origin, vertices V_i at distance R = w / sqrt(3), angles 90, 210, 330 degrees.
The boundary is three circular arcs of radius w, each centred on a vertex and joining the other two.

support(phi): the boundary point whose outward normal points at angle phi (body frame). Arc i (centred on V_i) owns
the normals within 30 degrees of angle(V_i) + 180; corner V_i owns the normals within 30 degrees of angle(V_i).

Rolling on flat ground without slipping (y = 0, rolling toward +x): the body turns clockwise by alpha. The contact is
the support point for the downward normal. The ground contact advances by the arc length rolled (w per radian on an
arc, 0 while the body pivots on a corner), so one full turn advances pi w (the perimeter, Barbier).
A slab resting on top touches the support point for the upward normal, always straight above the ground contact at
height w (constant width), and advances w per radian.

In a square of side w the body touches all four sides at every angle (its width is w in x and in y), so its placement
is the square corner minus the body's lower-left support; the swept region covers 2 sqrt(3) + pi / 6 - 3 of the square.
"""
import functools
import math

import numpy as np

R = 1 / math.sqrt(3)
VANG = (90.0, 210.0, 330.0)
V = [(R * math.cos(math.radians(a)), R * math.sin(math.radians(a))) for a in VANG]
COVER = 2 * math.sqrt(3) + math.pi / 6 - 3          # exact swept fraction of the square


def _wrap(d):
    return (d + 180.0) % 360.0 - 180.0


def support(phi_deg, w=1.0):
    """body-frame boundary point with outward normal at phi (degrees)"""
    for i, a in enumerate(VANG):
        if abs(_wrap(phi_deg - a)) <= 30.0 + 1e-12:
            return (V[i][0] * w, V[i][1] * w), ("corner", i)
    for i, a in enumerate(VANG):
        if abs(_wrap(phi_deg - (a + 180.0))) <= 30.0 + 1e-12:
            p = math.radians(phi_deg)
            return (V[i][0] * w + w * math.cos(p), V[i][1] * w + w * math.sin(p)), ("arc", i)
    raise ValueError(phi_deg)


def rot(p, th):
    c, s = math.cos(th), math.sin(th)
    return (c * p[0] - s * p[1], s * p[0] + c * p[1])


def arc_measure(a0, a1):
    """degrees of normal angle inside arc ranges between a0 and a1 (a1 >= a0, any span)"""
    total = 0.0
    full, rem = divmod(a1 - a0, 360.0)
    total += full * 180.0
    a = a0 + full * 360.0
    # integrate the remainder on a fine exact partition at the 30-degree breakpoints
    pts = [a] + [b for b in np.arange(math.floor(a / 30) * 30 + 30, a + rem, 30.0)] + [a + rem]
    for x0, x1 in zip(pts, pts[1:]):
        mid = (x0 + x1) / 2
        if support(mid % 360.0)[1][0] == "arc":
            total += x1 - x0
    return total


def roll(alpha, w=1.0):
    """state after turning clockwise by alpha radians from the start pose (arc of V_0 on the ground, V_0 on top).
    Returns dict: centre (x, y), theta (body rotation, radians, counter-clockwise positive), contact x, slab x."""
    th = -alpha
    phi = math.degrees(-math.pi / 2 - th)           # downward normal in the body frame = 270 + alpha
    p_b, kind = support(phi % 360.0, w)
    pw = rot(p_b, th)
    s = w * math.radians(arc_measure(270.0, 270.0 + math.degrees(alpha)))
    cx, cy = s - pw[0], -pw[1]
    q_b, _ = support((90.0 + math.degrees(alpha)) % 360.0, w)
    qw = rot(q_b, th)
    return dict(c=(cx, cy), theta=th, contact=s, kind=kind, top=(cx + qw[0], cy + qw[1]), slab=w * alpha)


def width(theta, direction_deg, w=1.0):
    """extent of the body turned by theta along a direction (the gap between two parallel jaws)"""
    d = math.radians(direction_deg)
    u = (math.cos(d), math.sin(d))
    ext = []
    for sgn in (1, -1):
        phi = math.degrees(math.atan2(sgn * u[1], sgn * u[0]) - theta)
        p, _ = support(phi % 360.0, w)
        pw = rot(p, theta)
        ext.append(pw[0] * u[0] + pw[1] * u[1])
    return ext[0] - ext[1]


def in_square(theta, w=1.0):
    """centroid position inside the square [0, w] x [0, w] for body rotation theta (body touches all 4 sides)"""
    left, _ = support(math.degrees(math.pi - theta) % 360.0, w)
    bot, _ = support(math.degrees(-math.pi / 2 - theta) % 360.0, w)
    return (-rot(left, theta)[0], -rot(bot, theta)[1])


def inside(px, py, cx, cy, theta, w=1.0):
    """signed margin (>0 inside) of points (arrays, same units as w) for the body at centre (cx, cy), rotation theta"""
    m = None
    for vx, vy in V:
        X, Y = rot((vx * w, vy * w), theta)
        d = w - np.hypot(px - (cx + X), py - (cy + Y))
        m = d if m is None else np.minimum(m, d)
    return m


@functools.lru_cache(4)
def first_cut(n=600, steps=480, span_deg=120.0, sign=1):
    """per-pixel first rotation angle (degrees) at which the body turning in the unit square covers the pixel centre
    (inf if never). Grid n x n over [0, 1]^2, y up (row 0 = bottom)."""
    g = (np.arange(n) + .5) / n
    X, Y = np.meshgrid(g, g)
    out = np.full((n, n), np.inf)
    for k in range(steps + 1):
        a = span_deg * k / steps
        th = sign * math.radians(a)
        cx, cy = in_square(th)
        m = inside(X, Y, cx, cy, th) >= 0
        out[m & np.isinf(out)] = a
    return out


def cut_fraction(angle_deg, n=600, sign=-1):
    """fraction of the square swept after turning angle_deg (0..120, clockwise by default), from the raster model"""
    fc = first_cut(n, 480, 120.0, sign)
    return float((fc <= angle_deg + 1e-9).mean())


def outline(theta, w=1.0, n=60):
    """closed boundary polygon in the body frame turned by theta (counter-clockwise)"""
    pts = []
    for i in range(3):
        a = VANG[i] + 180.0
        for j in range(n):
            p = math.radians(a - 30 + 60 * j / n)
            pts.append(rot((V[i][0] * w + w * math.cos(p), V[i][1] * w + w * math.sin(p)), theta))
    return pts


if __name__ == "__main__":
    print("one turn advances", roll(2 * math.pi)["contact"], "pi =", math.pi)
    print("slab height", min(roll(a)["top"][1] for a in np.linspace(0, 6.28, 999)),
          max(roll(a)["top"][1] for a in np.linspace(0, 6.28, 999)))
    cy = [roll(a)["c"][1] for a in np.linspace(0, 6.28, 999)]
    print("centre height", min(cy), max(cy), 1 - R, R)
    print("widths", min(width(t, d) for t in np.linspace(0, 6.3, 50) for d in (0, 37, 90)),
          max(width(t, d) for t in np.linspace(0, 6.3, 50) for d in (0, 37, 90)))
    print("cover", cut_fraction(120.0), COVER)
