"""Cover for The Broken Breadstick (studio-snap-v1). 1080x1920 JPEG; essential content inside y 240-1680, x 80-1000.
The film's own walnut board: a breadstick snapping in two places above the baking-paper triangle while the snaps rain
in as dots (mid-flood, no count and no answer), a question band on top and the title plate below. Times from qc.json."""
import json
import pathlib
import sys

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import snap_v1 as V  # noqa: E402
from kit import gfx as G, typo as Ty  # noqa: E402


def make(out):
    q = json.loads((pathlib.Path(__file__).resolve().parents[1] / "out" / V.ID / "qc.json").read_text())
    T = dict(q["times"])
    t = T["fl0"] + .42 * (T["fl1"] - T["fl0"])
    img = V.board().copy()
    light = np.zeros_like(img)
    V.LATE.clear()
    V.draw_paper(img, light, t, T)
    # a fresh snap above the paper: three pieces flying apart with crumbs
    lay = V.flat_layout(1, 520.0)
    for j, (c, ang, ln) in enumerate(lay):
        dx, dy, rot = (j - 1) * 34, (-14, 10, -8)[j], (.07, -.05, .09)[j]
        p0, p1 = V.seg_from((c[0] + dx, c[1] + dy), rot, ln)
        V.stick(img, light, p0, p1, j, w=32)
    u, v = V.SM.TRIALS[1]
    for k, uu in enumerate((u, v)):
        V.crumbs(img, .18, 0.0, (V.CX - V.L / 2 + uu * V.L, 520.0), seed=90 + k)
    img = np.clip(img.astype(np.float32) * V.vignette(), 0, 255).astype(np.uint8)
    G.glow(img, light, 20, 1.0)
    lay = img.copy()
    G.rrect(lay, (80, 250, 1000, 430), 30, (24, 14, 8))
    img[:] = G.mix(img, lay, .9)
    Ty.put(img, "SNAP IT TWICE AT RANDOM", 540, 312, 54, 900, V.GOLD, "mm")
    Ty.put(img, "can the 3 pieces make a triangle?", 540, 386, 38, 800, V.IVORY, "mm")
    lay = img.copy()
    G.rrect(lay, (110, 1480, 970, 1670), 30, (24, 14, 8))
    img[:] = G.mix(img, lay, .9)
    Ty.put(img, "The Broken Breadstick", 540, 1548, 50, 900, V.GOLD, "mm")
    Ty.put(img, "805 SCORE LAB", 540, 1626, 28, 800, (214, 200, 186), "mm")
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 94])


if __name__ == "__main__":
    make(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("/tmp/snap-cover.jpg"))
