"""RETIRED as a model on 31 Dec 2026: new covers are made with film_cover.py (clean cover standard).
Cover for The Penny That Doubles (owner, 22 Dec 2026: "extremely nice and high quality cover"; it is the first
impression on the profile grid). 1080x1920 JPEG; everything essential sits inside the 3:4 grid crop (y 240-1680) and
the 4:5 feed crop (y 285-1635), x 80-1000. The art is the film's own day-30 frame (the copper spiral storming around
the small $1,000,000 disc, drawn from the model), re-staged without HUD under a headline stack."""
import sys
import pathlib

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import penny_v104 as V  # noqa: E402
from kit import typo as Ty, gfx as G  # noqa: E402

P = V.P


def art_frame(t, T, tl):
    P.hud = lambda *a, **k: None
    cta, put = Ty.cta_block, Ty.put
    Ty.cta_block = lambda *a, **k: None
    Ty.put = lambda img, s, *a, **k: None if s == "@805scorelab" else put(img, s, *a, **k)

    class NoCap:
        end_t = 18.35

        def draw(self, *a):
            pass
    P.frame.cap = NoCap()
    img = P.frame(t, T, tl, 18.35)
    Ty.cta_block, Ty.put = cta, put
    return img


def make(t, T, tl, out):
    src = art_frame(t, T, tl)
    base = P.table().copy()
    R = 500
    cx, cy = 540, 880
    crop = src[cy - R:cy + R, cx - R:cx + R]
    yy, xx = np.mgrid[-R:R, -R:R]
    m = np.clip((R - np.hypot(xx, yy)) / 90, 0, 1)[..., None]
    X0, Y0 = 540 - R, 1090 - R
    roi = base[Y0:Y0 + 2 * R, X0:X0 + 2 * R].astype(np.float32)
    base[Y0:Y0 + 2 * R, X0:X0 + 2 * R] = (crop * m + roi * (1 - m)).astype(np.uint8)
    # a soft top shade so the headline sits on depth, not on texture
    yy_ = np.arange(1920, dtype=np.float32)[:, None, None]
    shade = 1 - .45 * np.clip(1 - np.abs(yy_ - 470) / 300, 0, 1) ** .8
    base[:] = (base * shade).astype(np.uint8)
    W = P.IVORY
    Ty.put(base, "WOULD YOU RATHER", 540, 318, 34, 800, P.COPPER, "mm")
    Ty.put(base, "$1,000,000 now", 540, 410, 104, 900, P.GOLD, "mm")
    Ty.put(base, "or 1\u00a2 that doubles", 540, 514, 76, 900, W, "mm")
    Ty.put(base, "every day for 30 days?", 540, 596, 56, 850, (226, 232, 238), "mm")
    P.soft_halo(base, 540, 1572, 330, 40, .7)
    Ty.put(base, "The math isn't close.", 540, 1572, 50, 900, P.GOLD, "mm")
    Ty.put(base, "805 SCORE LAB", 540, 1648, 24, 800, (176, 190, 200), "mm")
    base[:] = np.clip(base.astype(np.int16) + P.fine_grain(), 0, 255).astype(np.uint8)
    cv2.imwrite(str(out), cv2.cvtColor(base, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95])
    return out
