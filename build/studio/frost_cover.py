"""Cover for The Snowflake With No End (studio-frost-v1). 1080x1920 JPEG; essential content inside y 240-1680,
x 80-1000. The film's own window, ice and step-5 flake (drawn from koch_model), its circle, a question band on top and
the title plate below. No answer number on the cover."""
import pathlib
import sys

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import frost_v1 as V  # noqa: E402
from kit import gfx as G, typo as Ty  # noqa: E402


def make(out):
    t = 2.1
    img = V.background(t)
    light = np.zeros_like(img)
    C = (540.0, 930.0, 450.0)
    V.ring(img, light, C, t, 1.0, .5)
    P = V.to_scr(V.UL[V.NST], C)
    V.draw_flake(img, light, P, C, t=t)
    V.sparkles(light, P, 3.3, n=40, seed=5)
    G.glow(img, light, sigma=14, gain=1.15)
    lay = img.copy()
    G.rrect(lay, (80, 250, 1000, 420), 30, (8, 12, 24))
    img[:] = G.mix(img, lay, .92)
    Ty.put(img, "AN EDGE THAT NEVER ENDS", 540, 310, 56, 900, V.GOLD, "mm")
    Ty.put(img, "so why does it fit on a window?", 540, 380, 38, 800, V.IVORY, "mm")
    lay = img.copy()
    G.rrect(lay, (110, 1480, 970, 1670), 30, (8, 12, 24))
    img[:] = G.mix(img, lay, .92)
    Ty.put(img, "The Snowflake With No End", 540, 1548, 54, 900, V.GOLD, "mm")
    Ty.put(img, "805 SCORE LAB", 540, 1626, 28, 800, (200, 206, 220), "mm")
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 94])


if __name__ == "__main__":
    make(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("/tmp/frost-cover.jpg"))
