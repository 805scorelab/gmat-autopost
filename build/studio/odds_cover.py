"""Cover for the chocolate box (studio-odds-v1): the finished 10 x 10 box of pralines. Clean cover standard (film_cover.py)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from film_cover import make  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
FILM = ROOT / "build" / "out" / "studio-odds-v1" / "studio-odds-v1.mp4"

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else ROOT / "build" / "out" / "sl-odds-v1" / "sl-odds-v1-cover.jpg"
    film = sys.argv[2] if len(sys.argv) > 2 else FILM
    make(out, "Add the first ten *odd* numbers", ground="navy", film=film, t=8.8, box=(188, 553, 892, 1257, 22))
