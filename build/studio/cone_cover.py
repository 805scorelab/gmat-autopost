"""Cover for the cone glass (studio-cone-v1): a cone glass filled to half its height. Clean cover standard (film_cover.py):
one title, one drawn object, flat ground, handle."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from film_cover import make  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
# rim at y 60 (radius 250), apex at y 460: half height y 260, liquid radius 125
ART = """<svg width="600" height="640" viewBox="0 0 600 640" xmlns="http://www.w3.org/2000/svg">
<defs><linearGradient id="lq" x1="0" x2="1"><stop offset="0" stop-color="#6e0a1e"/><stop offset=".45" stop-color="#c8183a"/>
<stop offset="1" stop-color="#5a0818"/></linearGradient></defs>
<path d="M300 460 L175 260 L425 260 Z" fill="url(#lq)"/>
<ellipse cx="300" cy="260" rx="125" ry="26" fill="#e84e62"/>
<ellipse cx="282" cy="256" rx="70" ry="12" fill="#f47a8a" opacity=".7"/>
<path d="M300 460 L50 60 M300 460 L550 60" stroke="#e6f2f6" stroke-width="6" fill="none" stroke-linecap="round"/>
<ellipse cx="300" cy="60" rx="250" ry="52" stroke="#e6f2f6" stroke-width="6" fill="none"/>
<path d="M120 110 L270 400" stroke="#ffffff" stroke-width="8" opacity=".3" stroke-linecap="round"/>
<rect x="291" y="458" width="18" height="130" fill="#c4d8de"/>
<ellipse cx="300" cy="598" rx="130" ry="26" fill="#c4d8de" stroke="#e6f2f6" stroke-width="5"/>
<line x1="20" y1="260" x2="580" y2="260" stroke="#ffce64" stroke-width="6" stroke-dasharray="22 14"/>
</svg>"""

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else ROOT / "build" / "out" / "sl-cone-v1" / "sl-cone-v1-cover.jpg"
    make(out, "Half the height. How *full?*", ground="black", art=ART)
