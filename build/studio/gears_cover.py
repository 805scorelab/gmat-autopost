"""Cover for One Lap, Two Turns (studio-gears-v1). 1080x1920 JPEG; everything essential inside the 3:4 grid crop
(y 240-1680) and the 4:5 feed crop (y 285-1635), x 80-1000. The art is drawn from the film's own model: the two
15-tooth wheels with the full cardioid the hand tip traces in one lap, the brass wheel back on top, hand up."""
import math
import pathlib
import sys

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import gears_v1 as Gm  # noqa: E402
from kit import typo as Ty  # noqa: E402


def make(out):
    cam = Gm.Cam(1.1, 0.0, Gm.RF, 540.0, 1110.0)
    img = Gm.plate(0.0, 1.0)
    yy = np.arange(1920, dtype=np.float32)[:, None, None]
    img[:] = (img * (1 - .35 * np.clip(1 - np.abs(yy - 450) / 260, 0, 1))).astype(np.uint8)
    Gm.draw_fixed(img, cam, Gm.RF, Gm.NF)
    pts = [Gm.hand_tip(*Gm.lap_pose(a, Gm.RF)) for a in np.linspace(0, 2 * math.pi, 600)]
    Gm.draw_trace(img, cam, pts, 1.0)
    c, psi = Gm.lap_pose(2 * math.pi, Gm.RF)
    Gm.draw_brass(img, cam, c, psi)
    Ty.put(img, "ONE LAP AROUND AN IDENTICAL GEAR", 540, 330, 34, 800, Gm.GOLD, "mm")
    Ty.put(img, "How many", 540, 438, 112, 900, Gm.IVORY, "mm")
    Ty.put(img, "turns?", 540, 560, 124, 900, Gm.GOLD, "mm")
    Ty.put(img, "It isn't 1.", 540, 1530, 60, 900, Gm.RUBY, "mm")
    Ty.put(img, "805 SCORE LAB", 540, 1612, 24, 800, (150, 164, 178), "mm")
    cv2.imwrite(str(out), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95])
    return out


if __name__ == "__main__":
    make(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("/tmp/gears-cover.jpg"))
