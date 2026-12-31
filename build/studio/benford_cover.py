"""Cover for Keep doubling (studio-benford-v1): the wheel of first digits, pocket 1 in gold. Clean cover standard (film_cover.py)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from film_cover import make  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
FILM = ROOT / "build" / "out" / "studio-benford-v1" / "studio-benford-v1.mp4"

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else ROOT / "build" / "out" / "sl-benford-v1" / "sl-benford-v1-cover.jpg"
    film = sys.argv[2] if len(sys.argv) > 2 else FILM
    make(out, "Why do *1s*<br>keep winning?", ground="navy", film=film, t=9.5, circle=(512, 930, 406), hub=(225, "1"))
