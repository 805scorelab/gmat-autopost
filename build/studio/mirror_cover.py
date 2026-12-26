"""Cover for The Laser in the Mirror Box (studio-mirror-v1). 1080x1920 JPEG; essential content inside y 240-1680,
x 80-1000. Drawn from the film's own frame at the moment the beam has made 4 of its 6 bounces (answer not shown),
with the question band on top and the title plate below."""
import json
import pathlib
import sys

import cv2

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import mirror_v1 as V  # noqa: E402
from kit import gfx as G, typo as Ty  # noqa: E402


def make(out):
    T = json.loads((V.pathlib.Path(__file__).resolve().parents[1] / "out" / V.ID / "qc.json").read_text())["times"]
    T["q"] = [0.0] * 5
    tl = [dict(words=[], start=0.0, end=T["end"])]
    s4 = V.WALLS[3][0] + .5                        # just after the 4th bounce
    t = T["fire"] + (T["exit"] - T["fire"]) * s4 / V.S_STOP
    assert V.bounces(t, T) == 4
    img = V.frame(t, T, tl, T["end"])
    lay = img.copy()
    G.rrect(lay, (80, 250, 1000, 420), 30, (12, 12, 16))
    img[:] = G.mix(img, lay, 1.0)
    Ty.put(img, "WHICH CORNER: A, B OR C?", 540, 310, 58, 900, V.GOLD, "mm")
    Ty.put(img, "a laser at 45 degrees in a box of mirrors", 540, 380, 36, 800, V.IVORY, "mm")
    lay = img.copy()
    G.rrect(lay, (110, 1480, 970, 1670), 30, (12, 12, 16))
    img[:] = G.mix(img, lay, 1.0)
    Ty.put(img, "The Laser in the Mirror Box", 540, 1548, 52, 900, V.GOLD, "mm")
    Ty.put(img, "805 SCORE LAB", 540, 1626, 28, 800, (200, 200, 210), "mm")
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 94])


if __name__ == "__main__":
    make(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("/tmp/mirror-cover.jpg"))
