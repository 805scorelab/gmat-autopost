"""Cover for Eight Perfect Shuffles (studio-shuffle-v1). 1080x1920 JPEG; essential content inside y 240-1680,
x 80-1000. Drawn from the film's own model: the ring of 51 seats with every card home and the threads of all eight
doubling hops, the bottom card in the middle, on the velvet mat."""
import math
import pathlib
import sys

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import shuffle_v1 as S  # noqa: E402
from kit import gfx as G, typo as Ty  # noqa: E402


def make(out):
    S.SPIN[0] = 0.0
    img = S.velvet().copy()
    light = np.zeros((S.H, S.W, 3), np.uint8)
    threads = np.zeros_like(light)
    cv2.circle(img, (int(S.RC[0]), int(S.RC[1])), int(S.RR), (120, 98, 56), 2, cv2.LINE_AA)
    for c in range(S.N - 1):
        for h in range(8):
            s0, s1 = S.seat_after(c, h), S.seat_after(c, h + 1)
            if s0 == s1:
                continue
            x0, y0, _ = S.ring_xy(s0, S.RR - 36)
            x1, y1, _ = S.ring_xy(s1, S.RR - 36)
            G.line(threads, (x0, y0), (x1, y1), tuple(int(v * .6) for v in S.hue_col(c)), 2)
    G.glow(img, threads, sigma=10, gain=1.0)
    for c in range(S.N - 1):
        x, y, a = S.ring_xy(c)
        S.draw_card(img, light, c, x, y, 1.0, S.TILE * 1.08, math.degrees(-(a + math.pi / 2)), centre=True)
    S.draw_card(img, light, S.N - 1, S.RC[0], S.RC[1], 1.0, S.TILE * 1.4, 0.0, centre=True)
    G.circle(light, S.RC, S.RR * 1.12, (36, 30, 14), 8)
    G.glow(img, light, sigma=26, gain=1.0)
    img[:] = (img.astype(np.float32) * S.vignette()[..., None]).astype(np.uint8)
    lay = img.copy()
    G.rrect(lay, (80, 250, 1000, 520), 30, (8, 12, 28))
    img[:] = G.mix(img, lay, .88)
    Ty.put(img, "52 CARDS. 8 PERFECT SHUFFLES.", 540, 320, 44, 900, S.IVORY, "mm")
    Ty.put(img, "Where does", 540, 395, 62, 900, S.GOLD, "mm")
    Ty.put(img, "every card end up?", 540, 466, 62, 900, S.GOLD, "mm")
    lay = img.copy()
    G.rrect(lay, (140, 1440, 940, 1650), 30, (8, 12, 28))
    img[:] = G.mix(img, lay, .85)
    Ty.put(img, "The Perfect Shuffle", 540, 1512, 58, 900, S.GOLD, "mm")
    Ty.put(img, "805 SCORE LAB", 540, 1600, 28, 800, (180, 186, 204), "mm")
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 94])


if __name__ == "__main__":
    make(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("/tmp/shuffle-cover.jpg"))
