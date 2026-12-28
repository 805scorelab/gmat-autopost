"""Cover for 100 Lockers (studio-lockers-v1). 1080x1920 JPEG; essential content inside y 240-1680, x 80-1000.
A frame of the encoded film in the middle of the passes (doors mixed open and shut, the answer not shown), with a
question band over the header and a title plate over the caption."""
import pathlib
import subprocess
import sys

import cv2

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import gfx as G, typo as Ty  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
GOLD, IVORY, AQUA = (255, 206, 100), (250, 242, 230), (112, 222, 232)


def make(out, t=6.0):
    mp4 = ROOT / "build" / "out" / "studio-lockers-v1" / "studio-lockers-v1.mp4"
    tmp = out.with_suffix(".src.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t}", "-i", str(mp4), "-frames:v", "1", str(tmp)], check=True)
    img = cv2.cvtColor(cv2.imread(str(tmp)), cv2.COLOR_BGR2RGB)
    tmp.unlink()
    lay = img.copy()
    G.rrect(lay, (64, 246, 1016, 480), 30, (10, 14, 22))
    img[:] = G.mix(img, lay, 1.0)
    Ty.put(img, "100 LOCKERS. 100 KIDS.", 540, 312, 60, 900, GOLD, "mm")
    Ty.put(img, "kid k flips every k-th door", 540, 392, 44, 800, IVORY, "mm")
    Ty.put(img, "all shut at the start", 540, 448, 32, 700, AQUA, "mm")
    lay = img.copy()
    G.rrect(lay, (52, 1370, 1028, 1672), 30, (10, 14, 22))
    img[:] = G.mix(img, lay, 1.0)
    Ty.put(img, "Which stay open?", 540, 1460, 84, 900, GOLD, "mm")
    Ty.put(img, "half? none? guess first", 540, 1556, 44, 800, IVORY, "mm")
    Ty.put(img, "805 SCORE LAB", 540, 1626, 28, 800, (196, 192, 210), "mm")
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 94])


if __name__ == "__main__":
    make(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("/tmp/claude-0/lockers-cover.jpg"))
