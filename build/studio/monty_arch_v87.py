"""Monty v87 asset change: an opened room must read as EMPTY to an unfamiliar viewer (V8.7 section 6).
The room behind an opened door now has a back wall, a floor and a lit plinth with nothing on it."""
import functools

import numpy as np

from kit import gfx as G
import monty_arch_v86 as A


@functools.lru_cache(4)
def interior(style="ivory"):
    S = A.STYLES[style]
    w, h = int(A.DWZ * A.PX), int(A.DOOR_H * A.PX)
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    xx = np.linspace(-1, 1, w, dtype=np.float32)[None, :, None]
    light = np.array((236, 222, 192), np.float32)
    img = light * (.62 + .3 * (1 - yy)) * (1 - .45 * xx ** 2)
    fy = int(h * .74)
    img[fy:] = np.array((96, 80, 60), np.float32) * (1 - .3 * xx[0] ** 2)
    img = img.clip(0, 255).astype(np.uint8)
    G.line(img, (0, fy), (w, fy), (120, 98, 70), 3)
    # spotlight pool and an empty plinth
    cx = w / 2
    
    G.poly(img, [(cx - 52, fy - 108), (cx + 52, fy - 108), (cx + 52, fy + 4), (cx - 52, fy + 4)], (70, 54, 40))
    G.poly(img, [(cx - 60, fy - 120), (cx + 60, fy - 120), (cx + 60, fy - 104), (cx - 60, fy - 104)], (120, 96, 70))
    G.poly(img, [(cx + 30, fy - 108), (cx + 52, fy - 108), (cx + 52, fy + 4), (cx + 30, fy + 4)], (48, 36, 26))
    return np.dstack([img, A.opening_mask(w, h, S["arch"])])
