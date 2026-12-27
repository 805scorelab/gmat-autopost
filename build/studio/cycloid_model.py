"""One authoritative model for studio-arch-v1 (the light on a rolling tire traces a cycloid).

World units: wheel radius r = 1. The wheel rolls to the right on the ground y = 0; after turning by theta its centre is
at (theta, 1) and the light (on the tire, touching the ground at theta = 0) is at
    P(theta) = (theta - sin theta, 1 - cos theta).
Arc length of the light's path: s(theta) = 4 (1 - cos(theta / 2)); one turn: s(2 pi) = 8 = 4 diameters.
The bike (the axle) moves 2 pi = pi diameters. Area under one arch: 3 pi = 3 wheels (wheel area pi).
"""
import math

import numpy as np

TAU = 2 * math.pi


def light(th):
    return th - math.sin(th), 1 - math.cos(th)


def arc_len(th):
    return 4 * (1 - math.cos(th / 2))


def theta_of_s(s):
    """inverse of arc_len on [0, 8]"""
    c = 1 - min(max(s, 0.0), 8.0) / 4
    return 2 * math.acos(max(-1.0, min(1.0, c)))


def tangent_angle(s):
    """direction of travel of the light at arc length s (radians from +x): pi/2 - theta/2"""
    return math.pi / 2 - theta_of_s(s) / 2


def morph_curve(k, n=400, x0=0.0, y0=0.0, k_end=None):
    """the light's path with every tangent angle scaled by (1 - k): length stays exactly 8 at every k.
    Returned points start at (x0, y0). k = 0 is the arch, k = 1 a horizontal segment of length 8."""
    s = np.linspace(0, 8, n)
    th = 2 * np.arccos(np.clip(1 - s / 4, -1, 1))
    ang = (np.pi / 2 - th / 2) * (1 - k)
    ds = s[1] - s[0]
    # midpoint integration of the unit tangent
    am = (ang[1:] + ang[:-1]) / 2
    x = np.concatenate([[0.0], np.cumsum(np.cos(am) * ds)]) + x0
    y = np.concatenate([[0.0], np.cumsum(np.sin(am) * ds)]) + y0
    return x, y


def polyline_length(x, y):
    return float(np.hypot(np.diff(x), np.diff(y)).sum())


def arch_height(x):
    """cycloid height above ground at abscissa x in [0, 2 pi]: bisection on theta - sin theta = x (monotone)"""
    x = np.clip(np.asarray(x, np.float64), 0, TAU)
    lo, hi = np.zeros_like(x), np.full_like(x, TAU)
    for _ in range(52):
        mid = (lo + hi) / 2
        below = mid - np.sin(mid) < x
        lo, hi = np.where(below, mid, lo), np.where(below, hi, mid)
    return 1 - np.cos((lo + hi) / 2)


def lobe_mask(X, Y, side):
    """left (side = -1) or right (+1) lobe: under the arch, above the ground, outside the middle wheel"""
    inside_arch = (X >= 0) & (X <= TAU) & (Y >= 0) & (Y <= arch_height(np.clip(X, 0, TAU)))
    out_wheel = (X - math.pi) ** 2 + (Y - 1) ** 2 >= 1
    half = (X <= math.pi) if side < 0 else (X >= math.pi)
    return inside_arch & out_wheel & half


_LOBE = {}


def lobe_area_below(h, n=1400):
    """area of one lobe below height h (h in [0, 2]); exact total pi at h = 2. Table by fine midpoint grid."""
    if "tab" not in _LOBE:
        xs = (np.arange(n) + .5) / n * math.pi
        ys = (np.arange(n) + .5) / n * 2
        X, Y = np.meshgrid(xs, ys)
        m = lobe_mask(X, Y, -1)
        row = m.sum(axis=1) * (math.pi / n) * (2 / n)
        cum = np.concatenate([[0.0], np.cumsum(row)])
        cum *= math.pi / cum[-1]                      # remove the grid's tiny discretisation error (< 0.1 %)
        _LOBE["tab"] = (np.linspace(0, 2, n + 1), cum)
    hs, cum = _LOBE["tab"]
    return float(np.interp(h, hs, cum))


def level_for_area(a):
    """height h whose lobe area below it equals a (0 <= a <= pi)"""
    lo, hi = 0.0, 2.0
    for _ in range(50):
        mid = (lo + hi) / 2
        if lobe_area_below(mid) < a:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


if __name__ == "__main__":
    assert abs(arc_len(TAU) - 8) < 1e-12
    for k in (0, .25, .5, .75, 1):
        x, y = morph_curve(k, 4000)
        print(k, round(polyline_length(x, y), 6), round(x[-1], 4), round(y[-1], 4))
    print("ratio", 8 / TAU, "lobe", lobe_area_below(2.0))
