"""Cover for The Ball That Bounces Forever (studio-bounce-v1). 1080x1920 JPEG; essential content inside y 240-1680,
x 80-1000. A frame of the encoded film inside the zoom (the same bounce repeating, ever smaller in truth), with a
question band over the header and a title plate over the ruler and caption (no answer shown)."""
import pathlib
import subprocess
import sys

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import gfx as G, typo as Ty  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
GOLD, IVORY, AQUA = (255, 206, 100), (250, 242, 230), (112, 222, 232)


def make(out, t=None):
    if t is None:
        import json
        q = json.loads((ROOT / 'build' / 'out' / 'studio-bounce-v1' / 'qc.json').read_text())
        t = q['times']['line'] - .12
    mp4 = ROOT / "build" / "out" / "studio-bounce-v1" / "studio-bounce-v1.mp4"
    tmp = out.with_suffix(".src.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t}", "-i", str(mp4), "-frames:v", "1", str(tmp)], check=True)
    img = cv2.cvtColor(cv2.imread(str(tmp)), cv2.COLOR_BGR2RGB)
    tmp.unlink()
    # a frame before the gold 3 s line appears; the band covers the clock: the cover asks, it does not answer
    lay = img.copy()
    G.rrect(lay, (64, 246, 1016, 560), 30, (10, 14, 26))
    img[:] = G.mix(img, lay, 1.0)
    Ty.put(img, "IT BOUNCES FOREVER.", 540, 318, 64, 900, GOLD, "mm")
    Ty.put(img, "so when does it stop?", 540, 404, 50, 800, IVORY, "mm")
    Ty.put(img, "each bounce: 1/4 as high", 540, 478, 34, 700, AQUA, "mm")
    lay = img.copy()
    G.rrect(lay, (52, 1310, 1028, 1672), 30, (10, 14, 26))
    img[:] = G.mix(img, lay, 1.0)
    Ty.put(img, "Never?", 540, 1420, 96, 900, GOLD, "mm")
    Ty.put(img, "an infinite bounce, timed", 540, 1520, 44, 800, IVORY, "mm")
    Ty.put(img, "805 SCORE LAB", 540, 1612, 28, 800, (196, 192, 210), "mm")
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 94])


if __name__ == "__main__":
    make(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("/tmp/claude-0/bounce-cover.jpg"))
