"""Cover for the four skaters (studio-chase-v1): a square rink with the four spiral trails meeting at the centre.
Clean cover standard (film_cover.py): one title, one drawn object, flat ground, handle."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from film_cover import make  # noqa: E402
import chase_model as CM  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
COLS = ["#f07060", "#48c8c4", "#a888ec", "#78c46e"]


def art():
    sc, c = 52.0, 320.0
    paths = []
    for k in range(4):
        pts = CM.path(k, CM.S - 1e-5, 0.0, 400)
        d = "M" + " L".join(f"{c + sc * x:.1f} {c - sc * y:.1f}" for x, y in pts)
        paths.append(f'<path d="{d}" stroke="#e2f0fa" stroke-width="9" fill="none" stroke-linecap="round"/>'
                     f'<path d="{d}" stroke="{COLS[k]}" stroke-width="4" fill="none" stroke-linecap="round"/>')
        x, y = CM.pos(k, 0)
        paths.append(f'<circle cx="{c + sc * x:.1f}" cy="{c - sc * y:.1f}" r="17" fill="{COLS[k]}" stroke="#f8f2e6" stroke-width="4"/>')
    return (f'<svg width="640" height="640" viewBox="0 0 640 640" xmlns="http://www.w3.org/2000/svg">'
            f'<rect x="40" y="40" width="560" height="560" rx="10" fill="#34566f" stroke="#8a6238" stroke-width="16"/>'
            f'<rect x="60" y="60" width="520" height="520" fill="none" stroke="#96bee2" stroke-width="2" opacity=".5"/>'
            + "".join(paths) + '<circle cx="320" cy="320" r="9" fill="#ffcc60"/></svg>')


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else ROOT / "build" / "out" / "sl-chase-v1" / "sl-chase-v1-cover.jpg"
    make(out, "They spiral forever. How *far?*", ground="navy", art=art())
