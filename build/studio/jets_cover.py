"""Cover for Which Jet Lands Farthest? (studio-jets-v1). 1080x1920 JPEG; essential content inside y 240-1680, x 80-1000.
A frame of the encoded film just before the first cork pops (full tank, five corked holes, no answer shown), with a
question band over the header and a title plate over the caption."""
import pathlib
import subprocess
import sys

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import gfx as G, typo as Ty  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
GOLD, IVORY = (246, 196, 92), (250, 242, 226)


def make(out, t=0.45):
    mp4 = ROOT / "build" / "out" / "studio-jets-v1" / "studio-jets-v1.mp4"
    tmp = out.with_suffix(".src.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t}", "-i", str(mp4), "-frames:v", "1", str(tmp)], check=True)
    img = cv2.cvtColor(cv2.imread(str(tmp)), cv2.COLOR_BGR2RGB)
    tmp.unlink()
    lay = img.copy()
    G.rrect(lay, (64, 246, 1016, 482), 30, (8, 16, 18))
    img[:] = G.mix(img, lay, 1.0)
    Ty.put(img, "5 HOLES, 1 TANK", 540, 306, 56, 900, GOLD, "mm")
    Ty.put(img, "which jet lands farthest?", 540, 384, 44, 800, IVORY, "mm")
    Ty.put(img, "ideal jets: level held steady, no air drag", 540, 444, 30, 700, (170, 184, 204), "mm")
    lay = img.copy()
    G.rrect(lay, (52, 1446, 1028, 1672), 30, (8, 16, 18))
    img[:] = G.mix(img, lay, 1.0)
    Ty.put(img, "Torricelli's Tank", 540, 1526, 60, 900, GOLD, "mm")
    Ty.put(img, "the middle, the bottom or the top?", 540, 1596, 30, 800, IVORY, "mm")
    Ty.put(img, "805 SCORE LAB", 540, 1642, 24, 800, (196, 188, 176), "mm")
    light = np.zeros_like(img)
    Ty.put(light, "?", 700, 1010, 380, 900, (150, 110, 40), "mm")
    light = cv2.GaussianBlur(light, (0, 0), 22)
    cv2.add(img, light, dst=img)
    Ty.put(img, "?", 700, 1010, 340, 900, GOLD, "mm", .92)
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 94])


if __name__ == "__main__":
    make(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("/tmp/jets-cover.jpg"))
