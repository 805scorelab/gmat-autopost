"""Cover for The Leaning Stack (studio-overhang-v1). 1080x1920 JPEG; everything essential inside the 3:4 grid crop
(y 240-1680) and the 4:5 feed crop (y 285-1635), x 80-1000. Drawn from the film's own model: the settled harmonic
stack of 4 blocks (exact positions r_j = sum 1/(2i)), the top block 1/24 clear of the table edge, its steps in gold."""
import pathlib
import sys
from fractions import Fraction as Fr

import cv2

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import overhang_v1 as O  # noqa: E402
from kit import gfx as G, typo as Ty  # noqa: E402


def make(out):
    cam = (420.0, 455.0, 1290.0)
    img = O.background(cam, 0.0)
    O.draw_desk(img, cam)
    m = 4
    blocks = [(j, float(O.r_end(j, m)) - 1, (m - j) * O.HB) for j in range(1, m + 1)]
    assert abs(blocks[0][1] - 1 / 24) < 1e-12                 # the top block's inner end is 1/24 past the edge
    O.contact_shadow(img, cam, blocks)
    for j, x, y in sorted(blocks, key=lambda b: b[2]):
        O.draw_block(img, cam, x, y, j, outline=(255, 226, 150) if j == 1 else None)
    lay = img.copy()
    G.dashed(lay, O.P(cam, 0, 0), O.P(cam, 0, m * O.HB + .15), (214, 224, 218), 3, 14, 10)
    img[:] = G.mix(img, lay, .9)
    for k, x0, x1, y in O.step_bars(blocks, m):
        a, b = O.P(cam, x0, y), O.P(cam, x1, y)
        G.poly(img, [(a[0], a[1] - 5), (b[0], b[1] - 5), (b[0], b[1] + 5), (a[0], a[1] + 5)], O.GOLD)
        O.frac(img, Fr(1, 2 * k), (a[0] + b[0]) / 2, a[1] + 42, 30, O.GOLD, tag=f"c{k}")
    O.com_marks(img, cam, blocks, 0.0, {}, 1.0)
    p = O.P(cam, 0, (m - .5) * O.HB)
    O.frac(img, Fr(1, 24), p[0] - 62, p[1] - 40, 38, O.GOLD, tag="gap")
    Ty.put(img, "CAN 4 BLOCKS HANG", 540, 330, 50, 900, O.IVORY, "mm")
    Ty.put(img, "PAST THE EDGE?", 540, 400, 50, 900, O.IVORY, "mm")
    O.frac(img, Fr(25, 24), 450, 540, 70, O.GOLD, tag="big")
    Ty.put(img, "blocks", 548, 540, 46, 800, O.GOLD, "lm")
    Ty.put(img, "The top one clears the table.", 540, 1520, 50, 900, O.IVORY, "mm")
    Ty.put(img, "805 SCORE LAB", 540, 1600, 28, 800, (170, 190, 188), "mm")
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 94])


if __name__ == "__main__":
    make(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("/tmp/overhang-cover.jpg"))
