"""Cover for The Square Wheel (studio-wheels-v1). 1080x1920 JPEG; essential content inside y 240-1680, x 80-1000.
Drawn from the film's own model: the square wheel on its catenary road, the arches it has painted in the colours of
its sides, the level axle trail and the glass of tea on the toymaker's bench."""
import math
import pathlib
import sys

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import wheels_v1 as Wm  # noqa: E402
from kit import gfx as G, typo as Ty  # noqa: E402


def make(out):
    img = Wm.wall().copy()
    light = np.zeros((Wm.H, Wm.W, 3), np.uint8)
    road = Wm.Road(4)
    s, ax, ay = 230.0, 540.0, 960.0
    d = 3 * Wm.period(4) + .45                      # mid-arch: the square visibly tilted on its road
    th = road.theta(d)
    assert abs(Wm.min_gap(road, d, 4, 4, 0, th)) < 1e-3
    Wm.draw_road(img, light, road, d, ax, ay, s, None, edge=s * .05)
    Wm.draw_trail(img, light, ax, ay, s)
    Wm.draw_wheel(img, light, ax, ay, s, 4, 4, 0.0, th)
    Wm.draw_tea(img, light, ax, ay, s, 1.0)
    G.glow(img, light, sigma=22, gain=1.0)
    img[:] = (img.astype(np.float32) * Wm.vignette()[..., None]).astype(np.uint8)
    lay = img.copy()
    G.rrect(lay, (80, 250, 1000, 500), 30, (6, 18, 20))
    img[:] = G.mix(img, lay, .88)
    Ty.put(img, "A SQUARE WHEEL", 540, 320, 50, 900, Wm.IVORY, "mm")
    Ty.put(img, "that rolls perfectly", 540, 395, 62, 900, Wm.GOLD, "mm")
    Ty.put(img, "smoothly?", 540, 462, 62, 900, Wm.GOLD, "mm")
    lay = img.copy()
    G.rrect(lay, (140, 1450, 940, 1660), 30, (6, 18, 20))
    img[:] = G.mix(img, lay, .85)
    Ty.put(img, "The Square Wheel", 540, 1522, 58, 900, Wm.GOLD, "mm")
    Ty.put(img, "805 SCORE LAB", 540, 1610, 28, 800, (180, 200, 200), "mm")
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 94])


if __name__ == "__main__":
    make(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("/tmp/wheels-cover.jpg"))
