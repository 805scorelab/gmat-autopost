"""Cover for the sliding ladder and the wheel that draws straight lines (studio-ladder-v1). 1080x1920 JPEG; essential content inside y 240-1680, x 80-1000.
A frame of the encoded film as the eight rim lanterns trace their straight lines, with a question band over the
header and a title plate over the caption."""
import pathlib
import subprocess
import sys

import cv2

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import gfx as G, typo as Ty  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
GOLD, IVORY, AQUA = (255, 206, 100), (250, 242, 230), (206, 216, 230)


def make(out, t=14.7):
    mp4 = ROOT / "build" / "out" / "studio-ladder-v1" / "studio-ladder-v1.mp4"
    tmp = out.with_suffix(".src.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t}", "-i", str(mp4), "-frames:v", "1", str(tmp)], check=True)
    img = cv2.cvtColor(cv2.imread(str(tmp)), cv2.COLOR_BGR2RGB)
    tmp.unlink()
    lay = img.copy()
    G.rrect(lay, (64, 246, 1016, 480), 30, (10, 14, 22))
    img[:] = G.mix(img, lay, 1.0)
    Ty.put(img, "A LADDER SLIPS DOWN A WALL", 540, 312, 50, 900, GOLD, "mm")
    Ty.put(img, "and turns into a wheel", 540, 392, 44, 800, IVORY, "mm")
    Ty.put(img, "rolling inside a brass ring", 540, 448, 32, 700, AQUA, "mm")
    lay = img.copy()
    G.rrect(lay, (52, 1370, 1028, 1672), 30, (10, 14, 22))
    img[:] = G.mix(img, lay, 1.0)
    Ty.put(img, "Circles drawing lines?", 540, 1460, 70, 900, GOLD, "mm")
    Ty.put(img, "what does its middle draw? guess first", 540, 1556, 38, 800, IVORY, "mm")
    Ty.put(img, "805 SCORE LAB", 540, 1626, 28, 800, (196, 192, 210), "mm")
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 94])


if __name__ == "__main__":
    make(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("/tmp/claude-0/ladder-cover.jpg"))
