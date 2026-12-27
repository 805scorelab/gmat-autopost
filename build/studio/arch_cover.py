"""Cover for The Light on the Tire (studio-arch-v1). 1080x1920 JPEG; essential content inside y 240-1680, x 80-1000.
The film's own night street: the wheel mid-roll with its long-exposure light trail half drawn and the wet tire print
on the road, a question band on top and the title plate below. No answer on the cover. Times come from qc.json."""
import json
import pathlib
import sys

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import arch_v1 as V  # noqa: E402
from kit import gfx as G, typo as Ty  # noqa: E402


def make(out):
    q = json.loads((pathlib.Path(__file__).resolve().parents[1] / "out" / V.ID / "qc.json").read_text())
    T = dict(q["times"])
    t = T["m0"] + .62 * (T["m1"] - T["m0"])
    cam = (178.0, 2.7, 1.25)
    img = np.clip(V.sky(), 0, 255).astype(np.uint8)
    light = np.zeros_like(img)
    V.draw_bokeh(light, t, cam)
    V.LATE.clear()
    V.draw_wheel(img, light, cam, V.roll_theta(t, T))
    V.draw_trail(img, light, t, T, cam)
    V.reflection(img, light, cam)
    V.draw_print(img, light, t, T, cam)
    img = np.clip(img.astype(np.float32) * V.vignette(), 0, 255).astype(np.uint8)
    V.draw_rain(img, light, t)
    V.glow_only(img, light, 24, 1.2)
    cv2.add(img, (light * .45).astype(np.uint8), dst=img)
    lay = img.copy()
    G.rrect(lay, (80, 250, 1000, 430), 30, (12, 12, 24))
    img[:] = G.mix(img, lay, .9)
    Ty.put(img, "ONE TURN OF THE WHEEL", 540, 312, 54, 900, V.GOLD, "mm")
    Ty.put(img, "who goes farther: the bike or the light?", 540, 386, 36, 800, V.IVORY, "mm")
    lay = img.copy()
    G.rrect(lay, (110, 1480, 970, 1670), 30, (12, 12, 24))
    img[:] = G.mix(img, lay, .9)
    Ty.put(img, "The Light on the Tire", 540, 1548, 46, 900, V.GOLD, "mm")
    Ty.put(img, "805 SCORE LAB", 540, 1626, 28, 800, (196, 192, 210), "mm")
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 94])


if __name__ == "__main__":
    make(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("/tmp/arch-cover.jpg"))
