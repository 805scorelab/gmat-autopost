"""Cover for the cloakroom (studio-cloak-v1): the coat rack after shuffle 1, coat 10 home in gold. Clean cover standard (film_cover.py)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from film_cover import make  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
FILM = ROOT / "build" / "out" / "studio-cloak-v1" / "studio-cloak-v1.mp4"

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else ROOT / "build" / "out" / "sl-cloak-v1" / "sl-cloak-v1-cover.jpg"
    film = sys.argv[2] if len(sys.argv) > 2 else FILM
    make(out, "No coat finds its *owner?*", ground="black", film=film, t=1.1, box=(92, 456, 988, 972, 26))
