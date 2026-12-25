"""Cover for The Floor That Can't Be Tiled (studio-tiles-v1). 1080x1920 JPEG; essential content inside y 240-1680,
x 80-1000. Drawn from the film's own model: the floor with its two blue corners cut, try 1's 30 slabs laid, the two
bare white tiles ringed and the 31st slab hovering with nowhere to go."""
import math
import pathlib
import sys

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import tiles_v1 as V  # noqa: E402
from kit import gfx as G, typo as Ty  # noqa: E402


def make(out):
    img = V.courtyard().copy()
    light = np.zeros((V.H, V.W, 3), np.uint8)
    for r in range(8):
        for c in range(8):
            if (r, c) not in V.TM.CORNERS:
                V.draw_tile(img, (r, c), *V.cxy((r, c)))
    assert len(V.TRY[0]) == 30 and all(V.TM.colour(x) == 1 for x in V.BARE[0])
    for i, (a, b) in enumerate(V.TRY[0]):
        V.draw_slab(img, light, a, b, 1.0, 1.0, var=i % 6)
    for rc in V.BARE[0]:
        x, y = V.cxy(rc)
        G.polyline(img, [(x - 46, y - 46), (x + 46, y - 46), (x + 46, y + 46), (x - 46, y + 46)], V.ROSE, 4, closed=True)
        G.circle(light, (x, y), 50, tuple(int(v * .16) for v in V.ROSE))
    bx, by = V.cxy(V.BARE[0][1])
    G.over_center(img, V.slab_shadow(False), bx + 70, by - 40, .45)
    G.over_center(img, V.slab_sprite(False, 5), bx + 40, by - 96, 1.0, 1.02, 6)
    V.shade(img, 0)
    G.glow(img, light, sigma=20, gain=1.0)
    lay = img.copy()
    G.rrect(lay, (80, 250, 1000, 420), 30, (30, 16, 10))
    img[:] = G.mix(img, lay, .9)
    Ty.put(img, "CAN 31 SLABS COVER IT?", 540, 310, 62, 900, V.GOLD, "mm")
    Ty.put(img, "two corners cut, 62 tiles left", 540, 380, 40, 800, V.IVORY, "mm")
    lay = img.copy()
    G.rrect(lay, (110, 1480, 970, 1670), 30, (30, 16, 10))
    img[:] = G.mix(img, lay, .9)
    Ty.put(img, "The Floor That Can't Be Tiled", 540, 1548, 50, 900, V.GOLD, "mm")
    Ty.put(img, "805 SCORE LAB", 540, 1626, 28, 800, (210, 194, 180), "mm")
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 94])


if __name__ == "__main__":
    make(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("/tmp/tiles-cover.jpg"))
