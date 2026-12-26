"""Cover for 64 Panes, 65 Panes (studio-glass-v1). 1080x1920 JPEG; essential content inside y 240-1680, x 80-1000.
The film's own chapel wall, iron frame and the rebuilt 5 x 13 window with the slit of light glowing along its
diagonal (drawn from glass_model through glass_v1), a question band on top and the title plate below. No answer on
the cover. Times come from the render's qc.json."""
import json
import pathlib
import sys

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import glass_v1 as V  # noqa: E402
from kit import gfx as G, typo as Ty  # noqa: E402


def make(out):
    q = json.loads((pathlib.Path(__file__).resolve().parents[1] / "out" / V.ID / "qc.json").read_text())
    T = dict(q["times"])
    t = T["leak"] + .7
    cam = (72.0, 0.0, .6)
    img = np.zeros((V.H, V.W, 3), np.uint8)
    light = np.zeros_like(img)
    V.draw_world(img, light, t, T, cam)
    img = np.clip(img.astype(np.float32) * V.vignette(), 0, 255).astype(np.uint8)
    V.motes(img, light, t)
    V.glow_only(img, light, 26, 1.15)
    cv2.add(img, (light * .5).astype(np.uint8), dst=img)
    lay = img.copy()
    G.rrect(lay, (80, 250, 1000, 420), 30, (20, 14, 16))
    img[:] = G.mix(img, lay, .92)
    Ty.put(img, "64 PANES. SAME 4 PIECES.", 540, 310, 56, 900, V.GOLD, "mm")
    Ty.put(img, "so why does it count 65?", 540, 380, 40, 800, V.IVORY, "mm")
    lay = img.copy()
    G.rrect(lay, (110, 1480, 970, 1670), 30, (20, 14, 16))
    img[:] = G.mix(img, lay, .92)
    Ty.put(img, "The Window With a Pane Too Many", 540, 1548, 41, 900, V.GOLD, "mm")
    Ty.put(img, "805 SCORE LAB", 540, 1626, 28, 800, (200, 190, 184), "mm")
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 94])


if __name__ == "__main__":
    make(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("/tmp/glass-cover.jpg"))
