"""Cover for Cubes That Make a Square (studio-cubes-v1). 1080x1920 JPEG; everything essential inside the 3:4 grid crop
(y 240-1680) and the 4:5 feed crop (y 285-1635), x 80-1000. Drawn from the film's own model: the 10 x 10 square built
from cubes 1-4 (one colour per cube, the L-shaped borders visible) with cube 5 hovering above its corner."""
import pathlib
import sys

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import cubes_v1 as C  # noqa: E402
from kit import typo as Ty  # noqa: E402


def make(out):
    rects = [(0, 0, 1, 1, 1)] + [(x0, y0, w, h, n) for n in (2, 3, 4) for lay in C.slab_plan(n) for x0, y0, w, h in lay]
    assert sum(w * h for _, _, w, h, _ in rects) == 100
    cam = C.fit([(0, 0, 0, 10, 10, 1), (10, 10, 2.6, 5, 5, 5)], (110, 760, 970, 1500))
    img = C.background(cam, 0.0)
    occ = C.occupancy(rects)
    C.shadows(img, cam, [(x0, y0, 0, w, h, 1) for x0, y0, w, h, _ in rects], [(10, 10, 2.6, 5, 5, 5)])
    C.draw_layer(img, cam, rects, occ)
    C.draw_box(img, cam, 10, 10, 2.6, 5, 5, 5, C.TINT[5])
    C.sweep(img, cam, 10, 9.5, width=2.6, gain=.25)
    Ty.put(img, "ADD UP THESE CUBES", 540, 330, 40, 800, C.GOLD, "mm")
    parts = []
    for n in (1, 2, 3, 4):
        parts.append((f"{n}\u00b3", C.TXT[n], 900))
        if n < 4:
            parts.append(("+", C.SLATE_T, 700))
    C.multi(img, parts, 450, 100, cx=540)
    C.multi(img, [("=", C.SLATE_T, 700), ("10\u00b2", C.GOLD, 900)], 580, 128, cx=540)
    Ty.put(img, "Why is it always a square?", 540, 1590, 54, 900, C.IVORY, "mm")
    Ty.put(img, "805 SCORE LAB", 540, 1660, 28, 800, (176, 188, 200), "mm")
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 94])


if __name__ == "__main__":
    make(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("/tmp/cubes-cover.jpg"))
