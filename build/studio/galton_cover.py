"""Cover for The Board That Counts (studio-galton-v1). 1080x1920 JPEG; essential content inside y 240-1680, x 80-1000.
Drawn from the film's own model: the pin board with Pascal's numbers on its pins and the eleven bins filled with
exactly 1, 10, 45, 120, 210, 252, 210, 120, 45, 10, 1 beads (every one of the 1,024 paths once), the middle in gold."""
import pathlib
import sys

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import galton_v1 as Gm  # noqa: E402
from kit import gfx as G, typo as Ty  # noqa: E402


def make(out):
    img = Gm.cabinet().copy()
    light = np.zeros((Gm.H, Gm.W, 3), np.uint8)
    T = {"rows": -10.0}
    Gm.draw_walls(img, light, 1.0)
    Gm.draw_pins(img, light, 0.0, T, 1.0)
    assert sum(Gm.COUNTS) == 1024 and Gm.COUNTS[5] == 252
    for k, n in enumerate(Gm.COUNTS):
        sp = Gm.bead(int(Gm.BD), k == 5)
        for m in range(n):
            x, y = Gm.slot(k, m)
            G.over_center(img, sp, x, y)
    Gm.draw_floor(img, 0.0, 1.0)
    Gm.draw_base(img, 1.0)
    for k, n in enumerate(Gm.COUNTS):
        Ty.put(img, f"{n}", Gm.bin_x(k), Gm.FLOOR + 28, 28, 900, Gm.GOLD if k == 5 else Gm.IVORY, "mm")
    G.glow(img, light, sigma=20, gain=1.0)
    img[:] = (img.astype(np.float32) * Gm.vignette()[..., None]).astype(np.uint8)
    lay = img.copy()
    G.rrect(lay, (80, 250, 1000, 420), 30, (14, 6, 16))
    img[:] = G.mix(img, lay, .9)
    Ty.put(img, "WHY A BELL?", 540, 310, 66, 900, Gm.GOLD, "mm")
    Ty.put(img, "1,024 marbles, every path once", 540, 380, 40, 800, Gm.IVORY, "mm")
    lay = img.copy()
    G.rrect(lay, (140, 1480, 940, 1670), 30, (14, 6, 16))
    img[:] = G.mix(img, lay, .88)
    Ty.put(img, "The Board That Counts", 540, 1548, 54, 900, Gm.GOLD, "mm")
    Ty.put(img, "805 SCORE LAB", 540, 1626, 28, 800, (196, 182, 200), "mm")
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 94])


if __name__ == "__main__":
    make(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("/tmp/galton-cover.jpg"))
