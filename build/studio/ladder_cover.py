"""Cover for the sliding ladder (studio-ladder-v1): the ring with its straight lines of light. Clean cover standard (film_cover.py)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from film_cover import make  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
FILM = ROOT / "build" / "out" / "studio-ladder-v1" / "studio-ladder-v1.mp4"

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else ROOT / "build" / "out" / "sl-ladder-v1" / "sl-ladder-v1-cover.jpg"
    film = sys.argv[2] if len(sys.argv) > 2 else FILM
    make(out, "Can a circle draw *straight* lines?", ground="forest", film=film, t=17.2, circle=(540, 901, 440))
