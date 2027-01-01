"""One authoritative model for studio-stairs-v1 (the taxi staircase that never becomes the diagonal).

A square district, 1 km by 1 km, corner A = (0, 0) to corner B = (1, 1), coordinates in km. A taxi may only drive on
the streets. With n blocks per side (block size s = 1/n) the staircase route hugging the diagonal goes right s, up s,
n times: its inner corners (k s, k s) lie on the diagonal, its outer corners ((k + 1) s, k s) stick out by s / sqrt 2.
Length: n horizontal pieces of s plus n vertical pieces of s = 2 km for every n (all horizontal pieces together cover
the bottom edge once, all vertical pieces the right edge once).
Refinement n -> 2n: in every step the outer L (arms s/2 at the outer corner) turns 180 degrees about the centre of its
small square and becomes the inner L: the same pieces, so the same length.
The route gets as close as we like to the diagonal (s / sqrt 2 -> 0) but its length stays 2; the diagonal is
sqrt 2 = 1.41421 km; the gap 2 - sqrt 2 = 0.586 km = 586 m never closes."""
import math
from fractions import Fraction

LEVELS = [1, 2, 4, 8, 16, 32, 64, 128, 256]
DIAG = math.sqrt(2.0)
GAP_M = 1000 * (2 - DIAG)          # 585.79 m


def route(n):
    """vertices of the n-step staircase, floats (km)"""
    s = 1.0 / n
    pts = [(0.0, 0.0)]
    for k in range(n):
        pts.append(((k + 1) * s, k * s))
        pts.append(((k + 1) * s, (k + 1) * s))
    return pts


def route_exact(n):
    s = Fraction(1, n)
    pts = [(Fraction(0), Fraction(0))]
    for k in range(n):
        pts.append(((k + 1) * s, k * s))
        pts.append(((k + 1) * s, (k + 1) * s))
    return pts


def length(n):
    return 2.0                     # n * s + n * s


def off_m(n):
    """farthest distance of the route from the diagonal, metres (the outer corners)"""
    return 1000.0 / n / math.sqrt(2.0)


def off_label(n):
    m = off_m(n)
    return f"{m:.0f} m" if m >= 10 else f"{m:.1f} m"
