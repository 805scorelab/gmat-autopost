"""Cover for The Full Hotel (studio-hotel-v1). 1080x1920 JPEG; essential content inside y 240-1680, x 80-1000.
Drawn from the film's own scene: the full corridor (odd rooms left, even right) receding to the vanishing glow, every
door lit, one new guest waiting in the corridor."""
import pathlib
import sys

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import hotel_v1 as Hm  # noqa: E402
from kit import gfx as G, typo as Ty  # noqa: E402


def make(out):
    T = {"new_in": 0.0, "m1": 99, "m1d": .8, "m2": 99, "m2d": .8, "m3": 99, "m3d": .5, "free": 99, "n_go": 99,
         "coach": 99, "crane": 99, "craned": 1.25, "merge": 99, "merged": .85}
    t = 2.0
    cam = ((0.0, 1.5, .45), 0.0, 960)
    img = Hm.backdrop().copy()
    light = np.zeros((Hm.H, Hm.W, 3), np.uint8)
    gs = [g for g in Hm.guests(t, T) if g[0] == "gold"]
    gs.append(("new", (0.0, 1.0, 3.3), None, 0))
    occ = {room: kind for kind, _, room, _ in gs if room is not None}
    Hm.draw_corridor(img, cam, t, T, occ, light, 1.0)
    Hm.draw_lamps(img, cam, gs, light, t, T)
    G.glow(img, light, sigma=30, gain=1.0)
    img[:] = (img.astype(np.float32) * Hm.vignette()[..., None]).astype(np.uint8)
    lay = img.copy()
    G.rrect(lay, (80, 250, 1000, 560), 30, (16, 12, 12))
    img[:] = G.mix(img, lay, .88)
    Ty.put(img, "INFINITELY MANY ROOMS.", 540, 318, 44, 900, Hm.IVORY, "mm")
    Ty.put(img, "ALL FULL.", 540, 384, 44, 900, Hm.IVORY, "mm")
    Ty.put(img, "Room for one more?", 540, 482, 70, 900, Hm.GOLD, "mm")
    lay = img.copy()
    G.rrect(lay, (120, 1440, 960, 1650), 30, (16, 12, 12))
    img[:] = G.mix(img, lay, .85)
    Ty.put(img, "Hilbert's Hotel", 540, 1510, 58, 900, Hm.GOLD, "mm")
    Ty.put(img, "805 SCORE LAB", 540, 1600, 28, 800, (186, 194, 186), "mm")
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 94])


if __name__ == "__main__":
    make(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("/tmp/hotel-cover.jpg"))
