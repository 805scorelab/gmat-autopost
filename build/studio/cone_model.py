"""One authoritative model for studio-cone-v1 (half the height of a cone glass holds one eighth).

A cone glass: the bowl is a right circular cone, apex at the bottom, height HB and rim radius RB (world units, y up
from the apex). Liquid to height h is a cone similar to the bowl with scale s = h / HB, so its volume is
V(h) = V_full * (h / HB) ** 3, V_full = pi RB^2 HB / 3.
Eight equal shots fill the glass: shot volume V_full / 8. After n shots the level is at HB * (n / 8) ** (1 / 3):
one shot reaches exactly half the height; half full (4 shots) is at 2 ** (-1 / 3) = 79.37% of the height.
Why: the half-height liquid is the bowl shrunk by one half in width, depth and height. Stretching that small cone by 2
along one axis doubles its volume (a linear map scales volume by its determinant): width x2 -> 2 shots, depth x2 ->
4 shots, height x2 -> 8 shots = the full glass."""
import math

HB = 1.0            # bowl height (world units)
RB = 0.62           # rim radius
SHOTS = 8
V_FULL = math.pi * RB * RB * HB / 3


def level(n_shots):
    """liquid height (fraction of the bowl height) holding n_shots of 8"""
    return (max(0.0, n_shots) / SHOTS) ** (1.0 / 3.0)


def shots_at(frac_h):
    """shots of liquid held up to frac_h of the bowl height"""
    return SHOTS * max(0.0, frac_h) ** 3


def pct_full(frac_h):
    return 100.0 * max(0.0, frac_h) ** 3


HALF_FULL_H = 0.5 ** (1.0 / 3.0)          # 0.7937...
LEVELS = [level(n) for n in range(SHOTS + 1)]


def stretch_volume(sx, sz, sy):
    """shots held by the half-height cone stretched by sx (width), sz (depth), sy (height)"""
    return 1.0 * sx * sz * sy
