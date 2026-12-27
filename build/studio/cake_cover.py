"""Cover for The Candle Cuts (studio-cake-v1). 1080x1920 JPEG; essential content inside y 240-1680, x 80-1000.
A frame of the encoded film just as the sixth candle's knife starts across the cake (16 pieces, the doubling still
looks safe; no count and no answer), with a question band over the header and a title plate over the caption."""
import pathlib
import subprocess
import sys

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import gfx as G, typo as Ty  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
GOLD, IVORY = (246, 196, 92), (250, 242, 226)


def make(out, t=5.75):
    mp4 = ROOT / "build" / "out" / "studio-cake-v1" / "studio-cake-v1.mp4"
    tmp = out.with_suffix(".src.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t}", "-i", str(mp4), "-frames:v", "1", str(tmp)], check=True)
    img = cv2.cvtColor(cv2.imread(str(tmp)), cv2.COLOR_BGR2RGB)
    tmp.unlink()
    lay = img.copy()
    G.rrect(lay, (80, 246, 1000, 428), 30, (8, 16, 18))
    img[:] = G.mix(img, lay, 1.0)
    Ty.put(img, "1, 2, 4, 8, 16 PIECES", 540, 306, 56, 900, GOLD, "mm")
    Ty.put(img, "six candles: 32?", 540, 384, 40, 800, IVORY, "mm")
    lay = img.copy()
    G.rrect(lay, (110, 1452, 970, 1668), 30, (8, 16, 18))
    img[:] = G.mix(img, lay, 1.0)
    Ty.put(img, "The Candle Cuts", 540, 1526, 60, 900, GOLD, "mm")
    Ty.put(img, "one cut between every pair of candles", 540, 1596, 30, 800, IVORY, "mm")
    Ty.put(img, "805 SCORE LAB", 540, 1642, 24, 800, (196, 188, 176), "mm")
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 94])


if __name__ == "__main__":
    make(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("/tmp/cake-cover.jpg"))
