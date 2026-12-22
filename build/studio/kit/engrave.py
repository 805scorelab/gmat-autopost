"""Continuous engraved fields (805 Score Lab benchmark, penny v103).

zoom_field(): a guilloche of two crossing families of logarithmic spirals around a fixed centre, with rosette lobes.
A log spiral is self-similar under scaling, so the field keeps the same density at every camera zoom (a zoom is only
a shift of log r): no tiles, no seams, no repeating rectangles, and no pixelation at any scale. Lines are drawn with
an analytic pixel footprint (anti-aliased) and fade to their mean coverage where they would be closer than ~3 px,
so there is no moire near the centre.

Lessons kept here:
- never add large offsets to float32 texture coordinates (v102: a +1e6 offset quantised a note texture into blocks);
- a tiled texture enlarged on screen reads as software; prefer a continuous procedural field tied to world scale.
"""
import functools
import math

import numpy as np


@functools.lru_cache(4)
def _polar(H, W, cx, cy):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = xx + .5 - cx, -(yy + .5 - cy)
    r = np.hypot(dx, dy) + 1e-3
    return np.log(r).astype(np.float32), np.arctan2(dy, dx).astype(np.float32), r.astype(np.float32)


def _lines(phase, spacing, width):
    d = np.abs(phase - np.round(phase)) * spacing            # px to the nearest line
    cov = np.clip(width / 2 + .5 - d, 0, 1)
    f = np.clip((spacing - 3.0) / 4.0, 0, 1)                 # fade to mean coverage where lines crowd
    return cov * f + np.clip(width / spacing, 0, 1) * (1 - f)


def zoom_field(H, W, cx, cy, s, A=210.0, m=80, lobes=12, wob=.012, width=1.2):
    """(l1, l2, lobe) float32 maps in [0, 1] for a camera of s px per world unit centred on (cx, cy).
    Two families of shallow log spirals (phase = (A*u +/- m*theta) / 2pi, m an integer so the lines close) cross at
    about 2*atan(m/A); u is waved by `lobes` rosette petals, the classic guilloche netting"""
    lr, th, r = _polar(H, W, float(cx), float(cy))
    u = lr - np.float32(math.log(s))                          # world log-radius: zooming shifts u, nothing else
    u2 = u + np.float32(wob) * np.sin(lobes * th + 2.0 * u)
    spacing = (2 * math.pi / math.hypot(A, m)) * r
    k = 1 / (2 * math.pi)
    l1 = _lines(k * (A * u2 + m * th), spacing, width)
    l2 = _lines(k * (A * u2 - m * th), spacing, width)
    lobe = .5 + .5 * np.cos(lobes * th + 2.0 * u)
    return l1, l2, lobe.astype(np.float32)


@functools.lru_cache(2)
def light_map(H, W, lx, ly, sigma, floor=.80, vignette=.22):
    """deliberate illumination: a broad soft key light plus an edge vignette (multiplier map, float32)"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    key = np.exp(-((xx - lx) ** 2 + (yy - ly) ** 2) / (2 * sigma * sigma))
    ex, ey = (xx / W - .5) * 2, (yy / H - .5) * 2
    vig = 1 - vignette * np.clip(ex * ex * .6 + ey * ey * .5, 0, 1)
    return ((floor + (1 - floor) * key) * vig).astype(np.float32)
