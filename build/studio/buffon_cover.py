"""Cover for Matches That Find Pi (studio-buffon-v1). 1080x1920 JPEG; everything essential inside the 3:4 grid crop
(y 240-1680) and the 4:5 feed crop (y 285-1635), x 80-1000. Art: the film's own frame of the first 30 throws (drawn
from the model; crossing matches lit gold), re-staged without HUD under a headline stack.

    python3 build/studio/buffon_cover.py <post-id>
"""
import pickle
import sys
import pathlib

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import buffon_v1 as V  # noqa: E402
from kit import typo as Ty, gfx as G  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]


def make(post):
    tl, _ = pickle.load(open(ROOT / "build" / "out" / V.ID / "tl.pkl", "rb"))
    T = V.times(tl)
    end = V.end_at(T, tl)
    T["end"] = end
    put = Ty.put
    V.hud = lambda *a, **k: None
    Ty.put = lambda img, s, *a, **k: None
    Ty.cta_block = lambda *a, **k: None

    class NoCap:
        def draw(self, *a):
            pass
    V.frame.cap, V.frame.cap_end = NoCap(), end
    t = T["F0"] - .05
    img = V.frame(t, T, tl, end)
    Ty.put = put
    yy = np.arange(1920, dtype=np.float32)[:, None, None]
    shade = 1 - .55 * np.clip(1 - np.abs(yy - 470) / 330, 0, 1) ** .8
    shade *= 1 - .5 * np.clip((yy - 1440) / 260, 0, 1)
    img = (img * shade).astype(np.uint8)
    Ty.put(img, "BUFFON'S NEEDLE", 540, 318, 36, 850, V.GOLD, "mm")
    Ty.put(img, "Throw matches", 540, 414, 100, 900, V.IVORY, "mm")
    Ty.put(img, "on a floor.", 540, 520, 100, 900, V.IVORY, "mm")
    Ty.put(img, "They find π.", 540, 640, 118, 900, V.GOLD, "mm")
    lay = np.zeros_like(img)
    G.circle(lay, (540, 1560), 120, (60, 40, 14))
    G.glow(img, lay, sigma=60, gain=.6)
    Ty.put(img, "100,000 throws  →  3.14", 540, 1556, 54, 900, V.EMBER, "mm")
    Ty.put(img, "805 SCORE LAB", 540, 1636, 26, 800, (190, 176, 158), "mm")
    out = ROOT / "build" / "out" / post / f"{post}-cover.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95])
    return out


if __name__ == "__main__":
    print(make(sys.argv[1]))
