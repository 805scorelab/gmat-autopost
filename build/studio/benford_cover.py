"""Cover for Keep doubling (studio-benford-v1). 1080x1920 JPEG; essential content inside y 240-1680, x 80-1000.
A frame of the encoded film during the fountain (tube 1 already far above the dashed 1-in-9 line, the final count not
shown), with a question band over the header and a title plate over the caption."""
import pathlib
import subprocess
import sys

import cv2

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import gfx as G, typo as Ty  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
GOLD, IVORY, AQUA = (255, 206, 100), (250, 242, 230), (170, 226, 255)


def make(out, t=4.25):
    mp4 = ROOT / "build" / "out" / "studio-benford-v1" / "studio-benford-v1.mp4"
    tmp = out.with_suffix(".src.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t}", "-i", str(mp4), "-frames:v", "1", str(tmp)], check=True)
    img = cv2.cvtColor(cv2.imread(str(tmp)), cv2.COLOR_BGR2RGB)
    tmp.unlink()
    lay = img.copy()
    G.rrect(lay, (64, 246, 1016, 480), 30, (16, 8, 10))
    img[:] = G.mix(img, lay, 1.0)
    Ty.put(img, "KEEP DOUBLING", 540, 314, 72, 900, GOLD, "mm")
    Ty.put(img, "How often does it start with 1?", 540, 394, 46, 800, IVORY, "mm")
    Ty.put(img, "1, 2, 4, 8, 16, 32, 64, 128 ...", 540, 452, 32, 700, AQUA, "mm")
    lay = img.copy()
    G.rrect(lay, (52, 1392, 1028, 1676), 30, (16, 8, 10))
    img[:] = G.mix(img, lay, 1.0)
    Ty.put(img, "It's not 1 in 9.", 540, 1486, 84, 900, GOLD, "mm")
    Ty.put(img, "guess, then watch the beads", 540, 1576, 44, 800, IVORY, "mm")
    Ty.put(img, "805 SCORE LAB", 540, 1640, 28, 800, (200, 190, 196), "mm")
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 94])


if __name__ == "__main__":
    make(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("/tmp/claude-0/benford-cover.jpg"))
